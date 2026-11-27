#!/usr/bin/env node

import { existsSync, mkdirSync, writeFileSync } from "node:fs";
import { join, resolve } from "node:path";

const PASCAL_CASE = /^[A-Z][a-zA-Z0-9]*$/;

function printUsage() {
  console.log(`Usage:
  node scaffold-component.mjs <ComponentName> [--dir <outputDir>]

Examples:
  node scaffold-component.mjs Button
  node scaffold-component.mjs IconButton --dir components
`);
}

function parseArgs(argv) {
  const args = argv.slice(2);

  if (args.length === 0 || args.includes("--help") || args.includes("-h")) {
    printUsage();
    process.exit(args.length === 0 ? 1 : 0);
  }

  const componentName = args[0];
  const dirIndex = args.indexOf("--dir");
  const outputDir = dirIndex !== -1 ? args[dirIndex + 1] : "components";

  if (!componentName || !PASCAL_CASE.test(componentName)) {
    console.error(
      "Error: ComponentName must be PascalCase (e.g. Button, IconButton).",
    );
    process.exit(1);
  }

  if (dirIndex !== -1 && !outputDir) {
    console.error("Error: --dir requires a path argument.");
    process.exit(1);
  }

  return { componentName, outputDir };
}

function toCamelCase(name) {
  return name.charAt(0).toLowerCase() + name.slice(1);
}

function toKebabCase(name) {
  return name
    .replace(/([a-z0-9])([A-Z])/g, "$1-$2")
    .replace(/([A-Z])([A-Z][a-z])/g, "$1-$2")
    .toLowerCase();
}

function createComponentFile(componentName) {
  const camelName = toCamelCase(componentName);

  return `import type * as React from 'react';
import { tv, type VariantProps } from 'tailwind-variants';

const ${camelName} = tv({
  base: [
    // TODO: Design Mode UI に合わせて base クラスを定義する（theme トークンのみ使用）
  ],
  variants: {
    variant: {
      // TODO: バリアントを定義する
    },
    size: {
      // TODO: サイズバリアントを定義する
    },
  },
  defaultVariants: {
    variant: 'default',
    size: 'md',
  },
});

export type ${componentName}Props = {
  /** TODO: variant の説明を JSDoc で書く */
  variant?: NonNullable<VariantProps<typeof ${camelName}>['variant']>;
  /** TODO: size の説明を JSDoc で書く */
  size?: NonNullable<VariantProps<typeof ${camelName}>['size']>;
} & Omit<React.ComponentProps<'div'>, 'children'> & {
  children?: React.ReactNode;
};

/**
 * TODO: コンポーネントの用途・使い分けを JSDoc で書く
 *
 * @summary TODO: manifest 向けの短い要約
 */
export function ${componentName}({
  className,
  variant,
  size,
  children,
  ...props
}: ${componentName}Props) {
  return (
    <div className={${camelName}({ variant, size, className })} {...props}>
      {children}
    </div>
  );
}
`;
}

function createStoriesFile(componentName) {
  return `import type { Meta, StoryObj } from '@storybook/nextjs-vite';
import { ${componentName} } from '.';

const meta = {
  title: 'Components/${componentName}',
  component: ${componentName},
  tags: ['autodocs'],
  argTypes: {
    variant: {
      control: 'select',
      options: [],
    },
    size: {
      control: 'select',
      options: [],
    },
  },
} satisfies Meta<typeof ${componentName}>;

export default meta;
type Story = StoryObj<typeof meta>;

export const Default: Story = {
  args: {
    children: '${componentName}',
  },
};

// TODO: 全バリアント・主要状態の Story を追加する
// TODO: 各 Story に「いつ・なぜ使うか」の JSDoc + @summary を書く（argTypes.description は使わない）
`;
}

function scaffold({ componentName, outputDir }) {
  const dirName = toKebabCase(componentName);
  const targetDir = resolve(process.cwd(), outputDir, dirName);

  if (existsSync(targetDir)) {
    console.error(`Error: Directory already exists: ${targetDir}`);
    process.exit(1);
  }

  mkdirSync(targetDir, { recursive: true });

  const files = [
    ["index.tsx", createComponentFile(componentName)],
    ["index.stories.tsx", createStoriesFile(componentName)],
  ];

  for (const [filename, content] of files) {
    writeFileSync(join(targetDir, filename), content, "utf8");
  }

  console.log(`Created ${componentName} in ${targetDir}`);
  console.log("  - index.tsx");
  console.log("  - index.stories.tsx");
}

const options = parseArgs(process.argv);
scaffold(options);
