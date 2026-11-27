#!/usr/bin/env node
import {
  existsSync,
  readdirSync,
  readFileSync,
  statSync,
} from 'node:fs'
import { basename, dirname, extname, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

const __filename = fileURLToPath(import.meta.url)

const DECLARATION_KEYWORDS = [
  'Feature',
  'Rule',
  'Background',
  'Scenario Outline',
  'Scenario',
  'Example',
  'Examples',
]

const STEP_KEYWORDS = ['Given', 'When', 'Then', 'And', 'But']
const PRIMARY_STEP_KEYWORDS = ['Given', 'When', 'Then']

const IMPLEMENTATION_DETAIL_PATTERN =
  /(DB|database|データベース|SQL|Redis|テーブル|レコード|内部|実装|関数|メソッド|API|レスポンス|ステータスコード|state|store|cache|localStorage|sessionStorage)/i

function makeIssue({ severity, rule, message, filePath, line, blockIndex }) {
  return {
    severity,
    rule,
    message,
    filePath,
    line,
    blockIndex,
  }
}

function countTableColumns(line) {
  const trimmed = line.trim()

  if (!trimmed.startsWith('|') || !trimmed.endsWith('|')) {
    return null
  }

  return trimmed.split('|').slice(1, -1).length
}

function stripBom(value) {
  return value.replace(/^\uFEFF/, '')
}

function isIgnorableLine(trimmed) {
  return trimmed === '' || trimmed.startsWith('#') || trimmed.startsWith('@')
}

function isDeclarationLine(trimmed) {
  return DECLARATION_KEYWORDS.some((keyword) =>
    new RegExp(`^${keyword}:`).test(trimmed)
  )
}

function parseDeclaration(trimmed) {
  for (const keyword of DECLARATION_KEYWORDS) {
    const pattern = new RegExp(`^${keyword}:\\s*(.*)$`)
    const match = trimmed.match(pattern)

    if (match) {
      return {
        keyword,
        name: match[1].trim(),
      }
    }
  }

  return null
}

function parseStep(trimmed) {
  for (const keyword of STEP_KEYWORDS) {
    const pattern = new RegExp(`^${keyword}\\b\\s*(.*)$`)
    const match = trimmed.match(pattern)

    if (match) {
      return {
        keyword,
        text: match[1].trim(),
      }
    }
  }

  return null
}

function hasInvalidStepColon(trimmed) {
  return /^(Given|When|Then|And|But):/.test(trimmed)
}

function isScenarioKeyword(keyword) {
  return (
    keyword === 'Scenario' ||
    keyword === 'Example' ||
    keyword === 'Scenario Outline'
  )
}

function createScenario({ keyword, name, line }) {
  return {
    keyword,
    name,
    line,
    steps: [],
    resolvedSteps: [],
    examplesLine: null,
    examplesColumnCount: null,
    examplesRows: 0,
    hasExamplesColumnMismatch: false,
    isReadingExamples: false,
  }
}

function finalizeScenario({
  scenario,
  issues,
  filePath,
  blockIndex,
  scenarioNames,
}) {
  if (!scenario) {
    return
  }

  const presentSteps = new Set(scenario.resolvedSteps.map((step) => step.keyword))

  for (const keyword of PRIMARY_STEP_KEYWORDS) {
    if (!presentSteps.has(keyword)) {
      issues.push(
        makeIssue({
          severity: 'error',
          rule: 'scenario-missing-basic-step',
          message: `${scenario.keyword} "${scenario.name}" is missing ${keyword} step.`,
          filePath,
          line: scenario.line,
          blockIndex,
        })
      )
    }
  }

  if (scenario.keyword === 'Scenario Outline' && !scenario.examplesLine) {
    issues.push(
      makeIssue({
        severity: 'error',
        rule: 'outline-missing-examples',
        message: `Scenario Outline "${scenario.name}" must include Examples:.`,
        filePath,
        line: scenario.line,
        blockIndex,
      })
    )
  }

  if (scenario.steps.length > 8) {
    issues.push(
      makeIssue({
        severity: 'warning',
        rule: 'scenario-too-many-steps',
        message: `Scenario "${scenario.name}" has ${scenario.steps.length} steps. Keep one scenario focused on one behavior.`,
        filePath,
        line: scenario.line,
        blockIndex,
      })
    )
  }

  const whenSteps = scenario.resolvedSteps.filter((step) => step.keyword === 'When')

  if (whenSteps.length > 1) {
    issues.push(
      makeIssue({
        severity: 'warning',
        rule: 'multiple-when-steps',
        message: `Scenario "${scenario.name}" has ${whenSteps.length} When steps. Prefer one independent action per scenario.`,
        filePath,
        line: scenario.line,
        blockIndex,
      })
    )
  }

  for (const step of scenario.resolvedSteps) {
    if (
      step.keyword === 'Then' &&
      IMPLEMENTATION_DETAIL_PATTERN.test(step.text)
    ) {
      issues.push(
        makeIssue({
          severity: 'warning',
          rule: 'then-implementation-detail',
          message:
            'Then step appears to depend on implementation details instead of observable behavior.',
          filePath,
          line: step.line,
          blockIndex,
        })
      )
    }
  }

  if (scenario.name.length < 8) {
    issues.push(
      makeIssue({
        severity: 'warning',
        rule: 'scenario-name-too-short',
        message: `Scenario name "${scenario.name}" is too short to explain intent clearly.`,
        filePath,
        line: scenario.line,
        blockIndex,
      })
    )
  }

  const normalizedName = scenario.name.replace(/\s+/g, ' ').trim()
  const existingLine = scenarioNames.get(normalizedName)

  if (existingLine) {
    issues.push(
      makeIssue({
        severity: 'warning',
        rule: 'duplicate-scenario-name',
        message: `Scenario name "${scenario.name}" is duplicated.`,
        filePath,
        line: scenario.line,
        blockIndex,
      })
    )
  } else {
    scenarioNames.set(normalizedName, scenario.line)
  }

  const quotedStringCount = scenario.steps.reduce((count, step) => {
    const matches = step.text.match(/"[^"]+"/g)
    return count + (matches?.length ?? 0)
  }, 0)

  if (quotedStringCount >= 4) {
    issues.push(
      makeIssue({
        severity: 'warning',
        rule: 'ui-text-coupling',
        message: `Scenario "${scenario.name}" has many quoted strings. Check whether it depends too much on exact UI wording.`,
        filePath,
        line: scenario.line,
        blockIndex,
      })
    )
  }
}

function finalizeRule({ rule, issues, filePath, blockIndex }) {
  if (!rule) {
    return
  }

  if (rule.scenarioCount === 0) {
    issues.push(
      makeIssue({
        severity: 'warning',
        rule: 'rule-without-scenario',
        message: `Rule "${rule.name}" has no Scenario.`,
        filePath,
        line: rule.line,
        blockIndex,
      })
    )
  }
}

export function extractGherkinBlocks(content, filePath = 'input') {
  const extension = extname(filePath)

  if (extension === '.feature') {
    return [
      {
        content,
        startLine: 1,
      },
    ]
  }

  const blocks = []
  const fencePattern = /^```(?:gherkin|feature)\s*$/i
  const lines = stripBom(content).split(/\r?\n/)
  let isInBlock = false
  let blockLines = []
  let startLine = 1

  lines.forEach((line, index) => {
    const trimmed = line.trim()

    if (!isInBlock && fencePattern.test(trimmed)) {
      isInBlock = true
      blockLines = []
      startLine = index + 2
      return
    }

    if (isInBlock && trimmed === '```') {
      blocks.push({
        content: blockLines.join('\n'),
        startLine,
      })
      isInBlock = false
      blockLines = []
      return
    }

    if (isInBlock) {
      blockLines.push(line)
    }
  })

  return blocks
}

export function checkGherkinText(
  content,
  { filePath = 'input', startLine = 1, blockIndex = 0 } = {}
) {
  const lines = stripBom(content).split(/\r?\n/)
  const issues = []
  const scenarioNames = new Map()
  let hasFeature = false
  let featureLine = null
  let hasFeatureDescription = false
  let isBeforeFirstFeatureChild = false
  let hasRule = false
  let currentRule = null
  let currentScenario = null
  let lastResolvedStepKeyword = null

  const absoluteLine = (index) => startLine + index

  lines.forEach((line, index) => {
    const trimmed = line.trim()

    if (isIgnorableLine(trimmed)) {
      return
    }

    if (hasInvalidStepColon(trimmed)) {
      issues.push(
        makeIssue({
          severity: 'error',
          rule: 'step-keyword-must-not-use-colon',
          message: 'Given/When/Then/And/But must not use a colon.',
          filePath,
          line: absoluteLine(index),
          blockIndex,
        })
      )
    }

    const declaration = parseDeclaration(trimmed)

    if (declaration) {
      if (
        !hasFeature &&
        (isScenarioKeyword(declaration.keyword) ||
          declaration.keyword === 'Background' ||
          declaration.keyword === 'Rule')
      ) {
        issues.push(
          makeIssue({
            severity: 'error',
            rule: 'declaration-before-feature',
            message: `${declaration.keyword} appears before Feature:.`,
            filePath,
            line: absoluteLine(index),
            blockIndex,
          })
        )
      }

      if (declaration.keyword === 'Feature') {
        finalizeScenario({
          scenario: currentScenario,
          issues,
          filePath,
          blockIndex,
          scenarioNames,
        })
        finalizeRule({ rule: currentRule, issues, filePath, blockIndex })
        currentScenario = null
        currentRule = null
        hasFeature = true
        featureLine = absoluteLine(index)
        isBeforeFirstFeatureChild = true
        lastResolvedStepKeyword = null
        return
      }

      if (declaration.keyword === 'Rule') {
        finalizeScenario({
          scenario: currentScenario,
          issues,
          filePath,
          blockIndex,
          scenarioNames,
        })
        finalizeRule({ rule: currentRule, issues, filePath, blockIndex })
        currentScenario = null
        currentRule = {
          name: declaration.name,
          line: absoluteLine(index),
          scenarioCount: 0,
        }
        hasRule = true
        isBeforeFirstFeatureChild = false
        lastResolvedStepKeyword = null
        return
      }

      if (isScenarioKeyword(declaration.keyword)) {
        finalizeScenario({
          scenario: currentScenario,
          issues,
          filePath,
          blockIndex,
          scenarioNames,
        })
        currentScenario = createScenario({
          keyword: declaration.keyword,
          name: declaration.name,
          line: absoluteLine(index),
        })
        currentRule && (currentRule.scenarioCount += 1)
        isBeforeFirstFeatureChild = false
        lastResolvedStepKeyword = null
        return
      }

      if (declaration.keyword === 'Examples') {
        if (currentScenario) {
          currentScenario.examplesLine = absoluteLine(index)
          currentScenario.isReadingExamples = true
        }
        lastResolvedStepKeyword = null
        return
      }

      if (declaration.keyword === 'Background') {
        finalizeScenario({
          scenario: currentScenario,
          issues,
          filePath,
          blockIndex,
          scenarioNames,
        })
        currentScenario = null
        isBeforeFirstFeatureChild = false
        lastResolvedStepKeyword = null
        return
      }
    }

    if (isBeforeFirstFeatureChild && hasFeature && !isDeclarationLine(trimmed)) {
      hasFeatureDescription = true
    }

    if (currentScenario?.isReadingExamples) {
      const columnCount = countTableColumns(trimmed)

      if (columnCount !== null) {
        if (currentScenario.examplesColumnCount === null) {
          currentScenario.examplesColumnCount = columnCount
        } else {
          currentScenario.examplesRows += 1

          if (columnCount !== currentScenario.examplesColumnCount) {
            currentScenario.hasExamplesColumnMismatch = true
            issues.push(
              makeIssue({
                severity: 'error',
                rule: 'examples-column-mismatch',
                message: `Examples table has ${columnCount} columns but expected ${currentScenario.examplesColumnCount}.`,
                filePath,
                line: absoluteLine(index),
                blockIndex,
              })
            )
          }
        }
        return
      }
    }

    const step = parseStep(trimmed)

    if (!step) {
      return
    }

    if (step.keyword === 'And' || step.keyword === 'But') {
      if (!lastResolvedStepKeyword) {
        issues.push(
          makeIssue({
            severity: 'error',
            rule: 'and-but-without-previous-step',
            message: `${step.keyword} must follow Given, When, Then, And, or But.`,
            filePath,
            line: absoluteLine(index),
            blockIndex,
          })
        )
      }
    } else {
      lastResolvedStepKeyword = step.keyword
    }

    if (currentScenario) {
      currentScenario.steps.push({
        keyword: step.keyword,
        text: step.text,
        line: absoluteLine(index),
      })

      currentScenario.resolvedSteps.push({
        keyword:
          step.keyword === 'And' || step.keyword === 'But'
            ? lastResolvedStepKeyword
            : step.keyword,
        text: step.text,
        line: absoluteLine(index),
      })
    }
  })

  finalizeScenario({
    scenario: currentScenario,
    issues,
    filePath,
    blockIndex,
    scenarioNames,
  })
  finalizeRule({ rule: currentRule, issues, filePath, blockIndex })

  if (!hasFeature) {
    issues.unshift(
      makeIssue({
        severity: 'error',
        rule: 'missing-feature',
        message: 'Gherkin block must include Feature:.',
        filePath,
        line: startLine,
        blockIndex,
      })
    )
  }

  if (hasFeature && !hasFeatureDescription) {
    issues.push(
      makeIssue({
        severity: 'warning',
        rule: 'feature-missing-description',
        message: 'Feature should include a short user-value description.',
        filePath,
        line: featureLine,
        blockIndex,
      })
    )
  }

  if (hasFeature && !hasRule) {
    issues.push(
      makeIssue({
        severity: 'warning',
        rule: 'missing-rule',
        message: 'Feature should be grouped by one or more Rule blocks.',
        filePath,
        line: featureLine,
        blockIndex,
      })
    )
  }

  return issues
}

function walkTarget(targetPath) {
  if (!existsSync(targetPath)) {
    throw new Error(`Target does not exist: ${targetPath}`)
  }

  const stat = statSync(targetPath)

  if (stat.isDirectory()) {
    return readdirSync(targetPath, { withFileTypes: true }).flatMap((entry) => {
      if (entry.name === 'node_modules' || entry.name.startsWith('.git')) {
        return []
      }

      return walkTarget(join(targetPath, entry.name))
    })
  }

  if (stat.isFile() && ['.md', '.feature'].includes(extname(targetPath))) {
    return [targetPath]
  }

  return []
}

function defaultTargets() {
  const docsFeaturesPath = resolve(process.cwd(), 'docs/features')
  return existsSync(docsFeaturesPath) ? [docsFeaturesPath] : []
}

export function collectFiles(targets = []) {
  const resolvedTargets =
    targets.length > 0 ? targets.map((target) => resolve(target)) : defaultTargets()

  return Array.from(
    new Set(resolvedTargets.flatMap((target) => walkTarget(target)))
  ).sort()
}

export function checkFiles(files) {
  const results = files.map((filePath) => {
    const content = readFileSync(filePath, 'utf8')
    const blocks = extractGherkinBlocks(content, filePath)
    const issues = blocks.flatMap((block, blockIndex) =>
      checkGherkinText(block.content, {
        filePath,
        startLine: block.startLine,
        blockIndex,
      })
    )

    return {
      filePath,
      blockCount: blocks.length,
      issues,
    }
  })

  const issueCount = results.reduce((count, result) => {
    return count + result.issues.length
  }, 0)
  const errorCount = results.reduce((count, result) => {
    return (
      count +
      result.issues.filter((issue) => issue.severity === 'error').length
    )
  }, 0)
  const warningCount = issueCount - errorCount

  return {
    summary: {
      fileCount: files.length,
      blockCount: results.reduce((count, result) => count + result.blockCount, 0),
      errorCount,
      warningCount,
      issueCount,
    },
    results,
  }
}

function parseArgs(argv) {
  const options = {
    json: false,
    strict: false,
    help: false,
    targets: [],
  }

  for (const arg of argv) {
    if (arg === '--json') {
      options.json = true
      continue
    }

    if (arg === '--strict') {
      options.strict = true
      continue
    }

    if (arg === '--help') {
      options.help = true
      continue
    }

    options.targets.push(arg)
  }

  return options
}

function printHelp() {
  process.stdout.write(`Usage: node ${basename(__filename)} [options] [files-or-dirs...]

Options:
  --json      Print machine-readable JSON.
  --strict    Treat warnings as failures.
  --help      Show this message.

Defaults:
  No target arguments checks docs/features/**/*.md.
  Markdown files are checked via fenced \`\`\`gherkin or \`\`\`feature blocks.
  .feature files are checked as raw Gherkin.
`)
}

function formatText(result) {
  const lines = []

  lines.push(
    `Gherkin notation check: ${result.summary.errorCount} error(s), ${result.summary.warningCount} warning(s), ${result.summary.fileCount} file(s), ${result.summary.blockCount} block(s)`
  )

  for (const fileResult of result.results) {
    if (fileResult.issues.length === 0) {
      continue
    }

    lines.push('')
    lines.push(fileResult.filePath)

    for (const issue of fileResult.issues) {
      lines.push(
        `  ${issue.line}: [${issue.severity}] ${issue.rule} - ${issue.message}`
      )
    }
  }

  return `${lines.join('\n')}\n`
}

function main() {
  const options = parseArgs(process.argv.slice(2))

  if (options.help) {
    printHelp()
    return
  }

  const files = collectFiles(options.targets)
  const result = checkFiles(files)

  if (options.json) {
    process.stdout.write(`${JSON.stringify(result, null, 2)}\n`)
  } else {
    process.stdout.write(formatText(result))
  }

  const hasFailure =
    result.summary.errorCount > 0 ||
    (options.strict && result.summary.warningCount > 0)

  if (hasFailure) {
    process.exitCode = 1
  }
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  main()
}
