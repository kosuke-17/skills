# Button テンプレート例

tailwind-variants + CSF3 Story の参考実装。実装時は Design Mode UI に合わせてバリアントと theme トークンを調整する。
JSDoc / manifest 規約の詳細は [storybook-ai-best-practices.md](storybook-ai-best-practices.md) を参照。

## components/button/index.tsx

```tsx
import type * as React from "react";
import { tv, type VariantProps } from "tailwind-variants";

const button = tv({
  base: [
    "inline-flex items-center justify-center rounded-md font-medium transition-colors",
    "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
    "disabled:pointer-events-none disabled:opacity-50",
  ],
  variants: {
    variant: {
      primary: "bg-primary text-primary-foreground hover:bg-primary/90",
      secondary:
        "bg-secondary text-secondary-foreground hover:bg-secondary/80",
      tertiary:
        "bg-tertiary text-tertiary-foreground hover:bg-tertiary/80",
    },
    size: {
      sm: "h-8 px-3 text-sm",
      md: "h-10 px-4 text-sm",
      lg: "h-11 px-8 text-base",
    },
  },
  defaultVariants: {
    variant: "primary",
    size: "md",
  },
});

export type ButtonProps = {
  /** ボタンの見た目バリアント */
  variant?: NonNullable<VariantProps<typeof button>["variant"]>;
  /** ボタンのサイズ */
  size?: NonNullable<VariantProps<typeof button>["size"]>;
} & Omit<React.ComponentProps<"button">, "children"> & {
    children: React.ReactNode;
  };

/**
 * Button はルート遷移を伴わない操作に使う。遷移には Link を使う。
 *
 * @summary ルート遷移しない操作のためのボタン
 */
export function Button({
  className,
  variant,
  size,
  children,
  ...props
}: ButtonProps) {
  return (
    <button className={button({ variant, size, className })} {...props}>
      {children}
    </button>
  );
}
```

## components/button/index.stories.tsx

```tsx
import type { Meta, StoryObj } from "@storybook/nextjs-vite";
import { Button } from ".";

const meta = {
  title: "Components/Button",
  component: Button,
  tags: ["autodocs"],
  argTypes: {
    variant: {
      control: "select",
      options: ["primary", "secondary", "tertiary"],
    },
    size: {
      control: "select",
      options: ["sm", "md", "lg"],
    },
    disabled: {
      control: "boolean",
    },
  },
} satisfies Meta<typeof Button>;

export default meta;
type Story = StoryObj<typeof meta>;

export const Default: Story = {
  args: {
    children: "Button",
    variant: "primary",
    size: "md",
  },
};

export const Secondary: Story = {
  args: {
    children: "Secondary",
    variant: "secondary",
  },
};

export const Tertiary: Story = {
  args: {
    children: "Tertiary",
    variant: "tertiary",
  },
};

export const Small: Story = {
  args: {
    children: "Small",
    size: "sm",
  },
};

export const Large: Story = {
  args: {
    children: "Large",
    size: "lg",
  },
};

/**
 * disabled 状態ではクリックを受け付けず、視覚的にも非活性を示す。
 *
 * @summary 操作不可状態のボタン
 */
export const Disabled: Story = {
  args: {
    children: "Disabled",
    disabled: true,
  },
};
```
