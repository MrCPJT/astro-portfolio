import type { Locale } from "./locale";

// Interface text. Page copy lives in src/content, with Japanese under
// src/content/ja.

const en = {
  dateLocale: "en-GB",
  ogLocale: "en_GB",
  inEnglish: "English",
  present: "Present",
  header: {
    home: "Go to homepage",
    main: "Main",
    serif: "Serif text",
    fontTitle: "Switch between sans and serif text",
    theme: "Toggle colour theme",
    menu: "Menu",
    links: {
      "/": "Home",
      "/blog/": "Writings",
      "/projects/": "Projects",
      "/about/": "About",
    },
  },
  search: {
    open: "Search",
    placeholder: "Search the site",
    more: "Show more results",
  },
  scrollToTop: "Scroll to top",

  // Shown on the Japanese pages only.

  translation: {
    note: "Japanese content was translated from English using Opus 5.6.",
    link: "Read the English version of this page here",
  },
  footer: { changelog: "Changelog", elsewhere: "Elsewhere" },

  // The card at the end of the About page. The link goes to the launch post.

  aiUsage: {
    heading: "AI usage",
    before: "For this site, all front end was written using agents (see ",
    link: "launch post",
    after:
      " for details). Content in English is written by myself, except for some pieces drafted using LLMs and later refined.",
  },
  ogImageAlt:
    "Connor Tynan, Data Scientist working on uncertainty quantification",
  home: {
    title: "Connor Tynan | Portfolio",
    description:
      "Data Scientist working on uncertainty quantification in the Data Science and AI department at the National Physical Laboratory.",
    prompt: "Who is Connor Tynan?",
    confirm: "Temperature set to 0.",
    news: "News",
    projects: "Selected projects",
    allProjects: "All projects",
    writing: "Latest writing",
    allPosts: "All posts",
  },
  papers: {
    heading: "Recent papers",
    all: "All on Google Scholar",
    status: {
      published: "Published",
      preprint: "Preprint",
      "in-review": "Under review",
      "in-prep": "In preparation",
    },
    links: {
      pdf: "PDF",
      arxiv: "arXiv",
      doi: "DOI",
      code: "Code",
      post: "Post",
    },
  },
  about: {
    heading: "About",
    title: "About | Connor Tynan",
    description: "Background, experience and resume of Connor Tynan.",
    photo: "Connor Tynan",
    experience: "Experience",
    logo: (organisation: string) => `${organisation} logo`,
    modules: {
      show: "View modules",
      hide: "Hide modules",
    },
    resume: "Resume",
    resumeName: "Connor Tynan, resume",
    download: "Download resume",
    misc: "Miscellaneous",
    by: "By ",
  },
  project: {
    code: "Code",
    more: "More projects",
    outcome: "Outcome",
    read: "Read case study",
    otherTags: (count: number) => `+${count} more`,
    progress: {
      label: "Work in progress:",
      note: (date: string) =>
        `This page covers work up to and including ${date}. All content should be assumed preliminary and is expected to evolve as work continues.`,
    },
  },
  projects: {
    heading: "Projects",
    title: "Projects | Connor Tynan",
    description:
      "Data science case studies, notebook-backed analysis, and modelling projects.",
    filter: "Filter projects by year",
    all: "All",
    current: "Current",
    year: (year: number) => String(year),
  },
  writings: {
    heading: "Writings",
    title: "Writings | Connor Tynan",
    description:
      "Writing on data science, AI evaluation and building this site.",
    filter: "Filter by tag",
    filterLabel: "Filter posts by tag",
    clear: "Clear",
    more: "More posts",
    updated: (date: string) => `Updated ${date}`,
    comments: "Comments",
  },
  changelog: {
    heading: "Changelog",
    title: "Changelog | Connor Tynan",
    description: "How this site has changed since it launched, newest first.",
    empty: "No entries yet.",
  },
  notFound: {
    heading: "Page not found",
    title: "Page not found | Connor Tynan",
    description: "The page you were looking for does not exist.",
    text: "That page does not exist or has moved.",
  },
  feed: {
    title: "RSS Feed",
    language: "en-gb",
  },
};

const ja: typeof en = {
  dateLocale: "ja-JP",
  ogLocale: "ja_JP",
  inEnglish: "英語",
  present: "現在",
  header: {
    home: "ホームへ戻る",
    main: "メイン",
    serif: "明朝体で表示",
    fontTitle: "ゴシック体と明朝体を切り替える",
    theme: "配色を切り替える",
    menu: "メニュー",
    links: {
      "/": "ホーム",
      "/blog/": "記事",
      "/projects/": "プロジェクト",
      "/about/": "プロフィール",
    },
  },
  search: {
    open: "検索",
    placeholder: "サイト内を検索",
    more: "さらに表示",
  },
  scrollToTop: "ページの先頭へ戻る",
  translation: {
    note: "日本語のコンテンツは、Opus 5.6を使って英語から翻訳したものです。",
    link: "このページの英語版はこちら",
  },
  footer: { changelog: "更新履歴", elsewhere: "外部リンク" },
  aiUsage: {
    heading: "AIの利用について",
    before:
      "このサイトのフロントエンドは、すべてAIエージェントを使って書きました（詳しくは",
    link: "最初の記事",
    after:
      "をご覧ください）。英語のコンテンツは、LLMで下書きしてから手直しした一部のものを除き、私自身が書いたものです。",
  },
  ogImageAlt:
    "コナー・タイナン、不確かさの定量化に取り組むデータサイエンティスト",
  home: {
    title: "Connor Tynan | ポートフォリオ",
    description:
      "英国国立物理学研究所（NPL）のデータサイエンス・AI部門で、不確かさの定量化に取り組むデータサイエンティスト、コナー・タイナンのサイトです。",
    prompt: "コナー・タイナンとは？",
    confirm: "temperatureを0に設定しました。",
    news: "お知らせ",
    projects: "主なプロジェクト",
    allProjects: "すべてのプロジェクト",
    writing: "最近の記事",
    allPosts: "すべての記事",
  },
  papers: {
    heading: "最近の論文",
    all: "Google Scholarですべて見る",
    status: {
      published: "出版済み",
      preprint: "プレプリント",
      "in-review": "査読中",
      "in-prep": "投稿準備中",
    },
    links: {
      pdf: "PDF",
      arxiv: "arXiv",
      doi: "DOI",
      code: "コード",
      post: "記事",
    },
  },
  about: {
    heading: "プロフィール",
    title: "プロフィール | Connor Tynan",
    description: "コナー・タイナンのプロフィール、経歴、レジュメ。",
    photo: "コナー・タイナン",
    experience: "経歴",
    logo: (organisation: string) => `${organisation}のロゴ`,
    modules: {
      show: "履修科目を見る",
      hide: "履修科目を閉じる",
    },
    resume: "レジュメ",
    resumeName: "コナー・タイナンのレジュメ（英語）",
    download: "レジュメをダウンロード",
    misc: "その他",
    by: "著者：",
  },
  project: {
    code: "コード",
    more: "ほかのプロジェクト",
    outcome: "成果",
    read: "詳しく読む",
    otherTags: (count) => `ほか${count}件`,
    progress: {
      label: "進行中：",
      note: (date: string) =>
        `このページは${date}までの作業を対象としています。内容はすべて暫定的なものとお考えください。作業が進むにつれて変わる見込みです。`,
    },
  },
  projects: {
    heading: "プロジェクト",
    title: "プロジェクト | Connor Tynan",
    description:
      "データサイエンスの事例、ノートブックに基づく分析、モデリングのプロジェクト。",
    filter: "年でプロジェクトを絞り込む",
    all: "すべて",
    current: "進行中",
    year: (year) => `${year}年`,
  },
  writings: {
    heading: "記事",
    title: "記事 | Connor Tynan",
    description:
      "データサイエンス、AIの評価、このサイトの制作について書いた記事。",
    filter: "タグで絞り込む",
    filterLabel: "タグで記事を絞り込む",
    clear: "解除",
    more: "ほかの記事",
    updated: (date: string) => `${date}更新`,
    comments: "コメント",
  },
  changelog: {
    heading: "更新履歴",
    title: "更新履歴 | Connor Tynan",
    description: "公開してからのサイトの変更点を、新しい順にまとめています。",
    empty: "まだ記録はありません。",
  },
  notFound: {
    heading: "ページが見つかりません",
    title: "ページが見つかりません | Connor Tynan",
    description: "お探しのページは存在しません。",
    text: "このページは存在しないか、移動した可能性があります。",
  },
  feed: {
    title: "RSSフィード",
    language: "ja",
  },
};

export const UI: Record<Locale, typeof en> = { en, ja };
