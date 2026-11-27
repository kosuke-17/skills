import assert from 'node:assert/strict'
import {
  mkdtempSync,
  readFileSync,
  rmSync,
  writeFileSync,
} from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { spawnSync } from 'node:child_process'
import test from 'node:test'

import {
  checkFiles,
  checkGherkinText,
  collectFiles,
  extractGherkinBlocks,
} from './check.mjs'

const validGherkin = `Feature: ブログ検索
  訪問者が記事を検索して詳細へ移動できる。

  Rule: キーワードで絞り込む

    Scenario: タイトルに一致する記事を表示する
      Given 公開済み記事が存在する
      When 訪問者が検索キーワードを入力する
      Then キーワードに一致する記事が表示される
`

function issueRules(issues) {
  return issues.map((issue) => issue.rule)
}

test('valid gherkin passes without errors', () => {
  const issues = checkGherkinText(validGherkin)

  assert.equal(
    issues.filter((issue) => issue.severity === 'error').length,
    0
  )
})

test('extracts gherkin code blocks from markdown', () => {
  const blocks = extractGherkinBlocks(`# Spec

\`\`\`gherkin
${validGherkin}
\`\`\`
`, 'spec.md')

  assert.equal(blocks.length, 1)
  assert.match(blocks[0].content, /^Feature: ブログ検索/)
})

test('missing Feature is an error', () => {
  const issues = checkGherkinText(`Scenario: 検索する
  Given 公開済み記事が存在する
  When 訪問者が検索する
  Then 記事が表示される
`)

  assert.ok(issueRules(issues).includes('missing-feature'))
})

test('Scenario Outline without Examples is an error', () => {
  const issues = checkGherkinText(`Feature: 検索
  訪問者が検索できる。

  Rule: 入力値で絞り込む

    Scenario Outline: 入力値で検索する
      Given 公開済み記事が存在する
      When 訪問者が "<query>" を入力する
      Then 一致する記事が表示される
`)

  assert.ok(issueRules(issues).includes('outline-missing-examples'))
})

test('Examples table column mismatch is an error', () => {
  const issues = checkGherkinText(`Feature: 検索
  訪問者が検索できる。

  Rule: 入力値で絞り込む

    Scenario Outline: 入力値で検索する
      Given 公開済み記事が存在する
      When 訪問者が "<query>" を入力する
      Then "<result>" が表示される

      Examples:
        | query | result |
        | React |
`)

  assert.ok(issueRules(issues).includes('examples-column-mismatch'))
})

test('step keywords with colon are errors', () => {
  const issues = checkGherkinText(`Feature: 検索
  訪問者が検索できる。

  Rule: 入力値で絞り込む

    Scenario: タイトルに一致する記事を表示する
      Given: 公開済み記事が存在する
      When 訪問者が検索する
      Then 記事が表示される
`)

  assert.ok(issueRules(issues).includes('step-keyword-must-not-use-colon'))
})

test('collectFiles handles directories and checkFiles checks markdown blocks', () => {
  const dir = mkdtempSync(join(tmpdir(), 'gherkin-check-'))

  try {
    const filePath = join(dir, 'gherkin.md')
    writeFileSync(
      filePath,
      `# Gherkin

\`\`\`gherkin
${validGherkin}
\`\`\`
`,
      'utf8'
    )

    const files = collectFiles([dir])
    const result = checkFiles(files)

    assert.deepEqual(files, [filePath])
    assert.equal(result.summary.errorCount, 0)
    assert.equal(result.summary.blockCount, 1)
  } finally {
    rmSync(dir, { recursive: true, force: true })
  }
})

test('--strict treats warnings as command failure', () => {
  const dir = mkdtempSync(join(tmpdir(), 'gherkin-check-'))

  try {
    const filePath = join(dir, 'short.feature')
    writeFileSync(
      filePath,
      `Feature: 検索

Scenario: 短い
  Given 公開済み記事が存在する
  When 訪問者が検索する
  Then 記事が表示される
`,
      'utf8'
    )

    const result = spawnSync(
      process.execPath,
      ['.cursor/skills/bdd/gherkin-notation/scripts/check.mjs', '--strict', filePath],
      {
        cwd: process.cwd(),
        encoding: 'utf8',
      }
    )

    assert.equal(result.status, 1)
    assert.match(result.stdout, /warning/)
  } finally {
    rmSync(dir, { recursive: true, force: true })
  }
})

test('fixture file is readable by node test environment', () => {
  const source = readFileSync(
    '.cursor/skills/bdd/gherkin-notation/scripts/check.mjs',
    'utf8'
  )

  assert.match(source, /checkGherkinText/)
})
