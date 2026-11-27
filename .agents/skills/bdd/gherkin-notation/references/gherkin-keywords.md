リファレンス

Gherkin は、実行可能な仕様に構造と意味を与えるために、特別なキーワードの集合を使います。各キーワードは多くの自然言語に翻訳されていますが、このリファレンスでは英語のキーワードを使います。

Gherkin ドキュメントのほとんどの行は、いずれかのキーワードから始まります。

コメントは feature ファイル内のどこにでも書けますが、新しい行の先頭にだけ置けます。コメントは、0 個以上の空白に続けてハッシュ記号（#）を書き、その後にテキストを書きます。

Gherkin は現在、ブロックコメントをサポートしていません。

インデントにはスペースまたはタブを使えます。推奨されるインデント幅は 2 スペースです。例を示します。

Feature: Guess the word

# The first example has two steps

Scenario: Maker starts a game
When the Maker starts a game
Then the Maker waits for a Breaker to join

# The second example has three steps

Scenario: Breaker joins a game
Given the Maker has started a game with the word "silky"
When the Breaker joins the Maker's game
Then the Breaker must guess a word with 5 characters

各ステップの後続部分（キーワードの後ろ）は、ステップ定義と呼ばれるコードブロックに照合されます。

キーワードにはコロン（:）が必要なものと、不要なものがあります。コロンを付けてはいけないキーワードにコロンを追加すると、そのテストは無視されます。

キーワード

空行ではない各行は、Gherkin キーワードで始まり、その後に任意のテキストを続ける必要があります。例外は、Example/Scenario、Background、Scenario Outline、Rule の行の下に置かれる自由形式の説明文だけです。

主なキーワードは次のとおりです。

Feature
Rule（Gherkin 6 以降）
Example（または Scenario）
ステップ用の Given、When、Then、And、But（または \*）
Background
Scenario Outline（または Scenario Template）
Examples（または Scenarios）

補助的なキーワードもいくつかあります。

"""（Doc Strings）
|（Data Tables）
@（Tags）

#（Comments）

ローカライズ

Gherkin は多くの自然言語にローカライズされており、それぞれに対応するローカライズ済みキーワードがあります。

Feature

Feature キーワードの目的は、ソフトウェア機能の高レベルな説明を提供し、関連するシナリオをまとめることです。

Gherkin ドキュメントの最初の主要キーワードは、必ず Feature でなければなりません。Feature の後には : と、その機能を説明する短いテキストを続けます。

Feature の下には、さらに詳しい説明として自由形式のテキストを追加できます。

これらの説明行は Cucumber の実行時には無視されますが、レポートでは利用できます（公式 HTML formatter などのレポートツールに含まれます）。

Feature: Guess the word

The word guess game is a turn-based game for two players.
The Maker makes a word for the Breaker to guess. The game
is over when the Breaker guesses the Maker's word.

Example: Maker starts a game

名前と任意の説明文は、Cucumber にとって特別な意味を持ちません。これらの目的は、機能の簡単な説明やビジネスルール（一般的な受け入れ条件）の一覧など、機能の重要な側面を文書化する場所を提供することです。

Feature の自由形式の説明は、Background、Rule、Example、Scenario Outline（またはそれらのエイリアスキーワード）で始まる行が出てきた時点で終了します。

Feature の上にはタグを置けます。これにより、ファイルやディレクトリ構造とは独立して、関連する機能をグループ化できます。

1 つの .feature ファイルには、Feature を 1 つだけ書けます。

説明

Feature で説明した自由形式の説明文は、Example/Scenario、Background、Scenario Outline、Rule の下にも置けます。

行がキーワードで始まらない限り、好きな内容を書けます。

説明文は Markdown 形式で書けます。公式 HTML formatter を含む formatter はこれをサポートしています。

Rule

任意で使える Rule キーワードは、Gherkin v6 から導入されています。

Rule キーワードの目的は、実装されるべき 1 つのビジネスルールを表現することです。Feature に追加情報を与えます。Rule は、そのビジネスルールに属する複数のシナリオをまとめるために使います。Rule には、そのルールを具体的に示す 1 つ以上のシナリオを含めるべきです。

例:

# -- FILE: features/gherkin.rule_example.feature

Feature: Highlander

Rule: There can be only One

    Example: Only One -- More than one alive
      Given there are 3 ninjas
      And there are more than one ninja alive
      When 2 ninjas meet, they will fight
      Then one ninja dies (but not me)
      And there is one ninja less alive

    Example: Only One -- One alive
      Given there is only 1 ninja alive
      Then they will live forever ;-)

Rule: There can be Two (in some cases)

    Example: Two -- Dead and Reborn as Phoenix
      ...

Example

これは、ビジネスルールを説明する具体例です。ステップの一覧で構成されます。

Scenario キーワードは Example キーワードの同義語です。

ステップ数に制限はありませんが、1 つの example あたり 3 から 5 ステップを推奨します。ステップが多すぎると、仕様およびドキュメントとしての表現力が弱くなります。

example は仕様およびドキュメントであると同時に、テストでもあります。example 全体が、システムの実行可能な仕様になります。

Examples は次の同じパターンに従います。

初期コンテキストを説明する（Given ステップ）
イベントを説明する（When ステップ）
期待される結果を説明する（Then ステップ）

Steps

各ステップは Given、When、Then、And、But のいずれかで始まります。

Cucumber は、シナリオ内の各ステップを、書かれた順序で 1 つずつ実行します。Cucumber がステップを実行しようとするとき、実行すべき一致するステップ定義を探します。

ステップ定義を探すとき、キーワードは考慮されません。つまり、Given、When、Then、And、But のどれで始まっていても、同じテキストを持つステップを別々に定義することはできません。

Cucumber は次のステップを重複とみなします。

Given there is money in my account
Then there is money in my account

これは制限のように見えるかもしれませんが、より曖昧さが少なく、より明確なドメイン言語を考えることを促します。

Given my account has a balance of £430
Then my account should have a balance of £430

Given

Given ステップは、システムの初期コンテキスト、つまりシナリオの状況を説明するために使います。通常は、過去に発生したことを表します。

Cucumber が Given ステップを実行するとき、オブジェクトの作成や設定、テストデータベースへのデータ追加などによって、システムを明確に定義された状態にします。

Given ステップの目的は、ユーザー（または外部システム）がシステムとやり取りし始める前（When ステップの前）に、システムを既知の状態に置くことです。Given ではユーザー操作について語るのを避けてください。ユースケースを作成しているなら、Given は事前条件に相当します。

Given ステップが複数あっても問題ありません。2 つ目以降は And や But を使うと読みやすくなります。

例:

Mickey and Minnie have started a game
I am logged in
Joe has a balance of £42

When

When ステップは、イベントやアクションを説明するために使います。人がシステムとやり取りする場合もあれば、別のシステムによってトリガーされるイベントの場合もあります。

例:

Guess a word
Invite a friend
Withdraw money
Imagine it's 1922

ほとんどのソフトウェアは、人が手作業でもできることを実行します（効率は別として）。

技術やユーザーインターフェースを前提にしない example を考えるよう、強く意識してください。コンピューターが存在しなかった 1922 年を想像してみてください。

実装の詳細はステップ定義の中に隠すべきです。

Then

Then ステップは、期待される結果を説明するために使います。

Then ステップのステップ定義では、実際の結果（システムが実際に行うこと）と期待される結果（ステップがシステムに期待していること）を比較するために、アサーションを使うべきです。

結果は観測可能な出力であるべきです。つまり、システムから出てくるもの（レポート、ユーザーインターフェース、メッセージ）であり、データベース内のレコードのようにシステム内部に深く埋もれた振る舞いではありません。

例:

See that the guessed word was wrong
Receive an invitation
Card should be swallowed

Then ステップを実装するときにデータベースを見たくなるかもしれませんが、その誘惑には抵抗してください。

検証すべきなのは、ユーザー（または外部システム）から観測可能な結果だけです。データベースへの変更は、通常それに該当しません。

And, But

Given や Then が連続する場合、次のように書けます。

Example: Multiple Givens
Given one thing
Given another thing
Given yet another thing
When I open my eyes
Then I should see something
Then I shouldn't see something else

また、連続する Given や Then を And や But に置き換えることで、より自然な流れにできます。

Example: Multiple Givens
Given one thing
And another thing
And yet another thing
When I open my eyes
Then I should see something
But I shouldn't see something else

- Gherkin は通常のステップキーワードの代わりにアスタリスク（\*）を使うこともサポートしています。実質的に項目リストであるステップがある場合に便利です。And などの自然言語では読みづらい場合でも、箇条書きのように表現できます。

例:

Scenario: All done
Given I am out shopping
And I have eggs
And I have milk
And I have butter
When I check my list
Then I don't need anything

次のように表現できます。

Scenario: All done
Given I am out shopping

- I have eggs
- I have milk
- I have butter
  When I check my list
  Then I don't need anything

Background

Feature 内のすべてのシナリオで、同じ Given ステップを繰り返していることがあります。

すべてのシナリオで繰り返されているなら、それらのステップはシナリオを説明するうえで本質的ではなく、付随的な詳細である可能性があります。そのような Given ステップは Background セクションの下にまとめることで、文字どおり背景に移せます。

Background を使うと、その後に続くシナリオに文脈を追加できます。Background には 1 つ以上の Given ステップを含められます。これらは各シナリオの前、ただし Before hooks の後に実行されます。

Background は最初の Scenario/Example より前に、同じインデントレベルで配置します。

例:

Feature: Multiple site support
Only blog owners can post to a blog, except administrators,
who can post to all blogs.

Background:
Given a global administrator named "Greg"
And a blog named "Greg's anti-tax rants"
And a customer named "Dr. Bill"
And a blog named "Expensive Therapy" owned by "Dr. Bill"

Scenario: Dr. Bill posts to his own blog
Given I am logged in as Dr. Bill
When I try to post to "Expensive Therapy"
Then I should see "Your article was published."

Scenario: Dr. Bill tries to post to somebody else's blog, and fails
Given I am logged in as Dr. Bill
When I try to post to "Greg's anti-tax rants"
Then I should see "Hey! That's not your blog!"

Scenario: Greg posts to a client's blog
Given I am logged in as Greg
When I try to post to "Expensive Therapy"
Then I should see "Your article was published."

Background は Rule レベルでもサポートされています。例:

Feature: Overdue tasks
Let users know when tasks are overdue, even when using other
features of the app

Rule: Users are notified about overdue tasks on first use of the day
Background:
Given I have overdue tasks

    Example: First use of the day
      Given I last used the app yesterday
      When I use the app
      Then I am notified about overdue tasks

    Example: Already used today
      Given I last used the app earlier today
      When I use the app
      Then I am not notified about overdue tasks

...

Feature または Rule ごとに持てる Background ステップの集合は 1 つだけです。シナリオごとに異なる Background ステップが必要な場合は、シナリオの集合をより多くの Rule や Feature に分割することを検討してください。

Background より明示的でない代替手段として、conditional hooks も確認してください。

Background を使うためのヒント

クライアントが本当に知る必要のある状態でない限り、複雑な状態をセットアップするために Background を使わないでください。
たとえば、ユーザー名やサイト名がクライアントにとって重要でないなら、Given I am logged in as a site owner のような、より高レベルなステップを使ってください。

Background セクションは短く保ってください。
シナリオを読むとき、クライアントはこの内容を実際に覚えておく必要があります。Background が 4 行を超える場合は、関係の薄い詳細をより高レベルなステップに移すことを検討してください。

Background セクションを鮮やかにしてください。
印象に残る名前を使い、物語を語るようにしてください。人間の脳は、"User A"、"User B"、"Site 1" のような名前よりも、物語のほうをずっとよく追跡できます。

シナリオは短く保ち、数を増やしすぎないでください。
Background セクションが画面外にスクロールしてしまうと、読者は何が起きているのかを全体として把握できなくなります。より高レベルなステップを使うか、\*.feature ファイルを分割することを考えてください。

Scenario Outline

Scenario Outline キーワードは、同じ Scenario を値の組み合わせを変えて複数回実行するために使えます。

Scenario Template キーワードは Scenario Outline キーワードの同義語です。

異なる値を使うためにシナリオをコピー＆ペーストしていくと、すぐに面倒で反復的になります。

Scenario: eat 5 out of 12
Given there are 12 cucumbers
When I eat 5 cucumbers
Then I should have 7 cucumbers

Scenario: eat 5 out of 20
Given there are 20 cucumbers
When I eat 5 cucumbers
Then I should have 15 cucumbers

この 2 つの似たシナリオは、Scenario Outline にまとめられます。

Scenario outlines では、< > で囲まれたパラメーターを持つテンプレートを使うことで、これらのシナリオをより簡潔に表現できます。

Scenario Outline: eating
Given there are <start> cucumbers
When I eat <eat> cucumbers
Then I should have <left> cucumbers

Examples:
| start | eat | left |
| 12 | 5 | 7 |
| 20 | 5 | 15 |

Examples

Scenario Outline には、1 つ以上の Examples（または Scenarios）セクションを含める必要があります。そのステップはテンプレートとして解釈され、直接実行されることはありません。代わりに、Scenario Outline はその下の Examples セクションの各行ごとに 1 回ずつ実行されます（最初のヘッダー行は除きます）。

ステップでは、examples テーブルのヘッダーを参照する <> 区切りのパラメーターを使えます。Cucumber はステップをステップ定義に照合する前に、これらのパラメーターをテーブルの値に置き換えます。

Scenario Outline の説明文でもパラメーターを使えます。

複数行のステップ引数でもパラメーターを使えます。

ステップ引数

場合によっては、1 行に収まらない量のデータをステップに渡したいことがあります。この目的のために、Gherkin には Doc Strings と Data Tables があります。

Doc Strings

Doc Strings は、より大きなテキストをステップ定義に渡すときに便利です。

テキストは、3 つの二重引用符だけで構成される区切り行で囲みます。

Given a blog post named "Random" with Markdown body
"""
Some Title, Eh?
===============
Here is the first paragraph of my blog post. Lorem ipsum dolor sit amet,
consectetur adipiscing elit.
"""

ステップ定義では、このテキストを探してパターンに照合する必要はありません。ステップ定義の最後の引数として自動的に渡されます。

開始側の """ のインデントは重要ではありませんが、一般的にはそれを含むステップから 2 スペース分インデントします。一方、三重引用符の内側のインデントは重要です。Doc String の各行は、開始側の """ に合わせてインデントが取り除かれます。そのため、開始側の """ の列より深いインデントは保持されます。

Doc strings は、区切り文字として 3 つのバッククォートを使うこともサポートしています。

Given a blog post named "Random" with Markdown body

```
Some Title, Eh?
===============
Here is the first paragraph of my blog post. Lorem ipsum dolor sit amet,
consectetur adipiscing elit.
```

これは Markdown での記述に慣れている人にはなじみがあるでしょう。

バッククォートのツールサポート

現在のすべての Cucumber バージョンはバッククォートを区切り文字としてサポートしていますが、テキストエディターなど多くのツールはまだサポートしていません。

DocString には、それが含むコンテンツの種類を注釈として付けることができます。次のように、三重引用符の後にコンテンツタイプを指定します。

Given a blog post named "Random" with Markdown body
"""markdown
Some Title, Eh?
===============
Here is the first paragraph of my blog post. Lorem ipsum dolor sit amet,
consectetur adipiscing elit.
"""

コンテンツタイプのツールサポート

現在のすべての Cucumber バージョンはコンテンツタイプをサポートしていますが、テキストエディターなど多くのツールはまだサポートしていません。

Data Tables

Data Tables は、値の一覧をステップ定義に渡すときに便利です。

Given the following users exist:
| name | email | twitter |
| Aslak | aslak@cucumber.io | @aslak_hellesoy |
| Julien | julien@cucumber.io | @jbpros |
| Matt | matt@cucumber.io | @mattwynne |

Doc Strings と同様に、Data Tables もステップ定義の最後の引数として渡されます。

テーブルセルのエスケープ

テーブルセル内で改行文字を使いたい場合は、\n と書けます。セルの一部として | が必要な場合は、\| としてエスケープできます。最後に、\ が必要な場合は \\ でエスケープできます。

Data Table API

Cucumber は、ステップ定義内でテーブルを操作するための豊富な API を提供しています。詳細は Data Table API リファレンスを参照してください。

自然言語

Gherkin で選ぶ言語は、ユーザーやドメインエキスパートがそのドメインについて話すときに使う言語と同じであるべきです。2 つの言語間で翻訳することは避けるべきです。

これが、Gherkin が 70 を超える言語に翻訳されている理由です。

以下はノルウェー語で書かれた Gherkin シナリオです。

# language: no

Funksjonalitet: Gjett et ord

Eksempel: Ordmaker starter et spill
Når Ordmaker starter et spill
Så må Ordmaker vente på at Gjetter blir med

Eksempel: Gjetter blir med
Gitt at Ordmaker har startet et spill med ordet "bløtt"
Når Gjetter blir med på Ordmakers spill
Så må Gjetter gjette et ord på 5 bokstaver

feature ファイルの 1 行目にある # language: ヘッダーは、Cucumber に使用する自然言語を伝えます。たとえば、フランス語なら # language: fr です。このヘッダーを省略すると、Cucumber はデフォルトで英語（en）を使います。

Cucumber の実装によっては、設定でデフォルト言語を指定できるものもあります。その場合、すべてのファイルに # language ヘッダーを置く必要はありません。
