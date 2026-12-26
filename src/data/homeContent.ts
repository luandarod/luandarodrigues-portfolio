import { numeros } from './numeros';

const N = { en: numeros('en'), pt: numeros('pt') };

export type LocaleCode = 'en' | 'pt-BR';
export type ClusterKey = 'health' | 'models' | 'ops';
export type PanelId = 'projects' | 'notebooks' | 'methodtab' | 'stack' | 'background';

export interface LinkItem {
  label: string;
  href: string;
  external?: boolean;
}

export interface MetricItem {
  value: string;
  label: string;
}

export interface BoxItem {
  label: string;
  title: string;
  text: string;
  cluster?: ClusterKey;
}

export interface ProjectMetaItem {
  label: string;
  title: string;
  text: string;
}

export interface ProjectItem {
  number: string;
  metric: string;
  title: string;
  summary: string;
  cluster: ClusterKey;
  meta: ProjectMetaItem[];
  metaLine: string;
  actions: LinkItem[];
}

export interface NotebookReportItem {
  theme: string;
  title: string;
  result: string;
  methods: string[];
  href: string;
  linkLabel: string;
}

export interface FeaturedStat {
  label: string;
  value: string;
  text: string;
}

export interface FeaturedArticle {
  label: string;
  title: string;
  text: string;
}

export interface HomeContent {
  lang: LocaleCode;
  title: string;
  description: string;
  alternateHrefLang: string;
  alternateHref: string;
  topNav: LinkItem[];
  languageSwitch: LinkItem;
  sidebar: {
    role: string;
    intro: string;
    graphLabel: string;
    links: LinkItem[];
  };
  hero: {
    eyebrow: string;
    title: {
      before: string;
      accent: string;
      after?: string;
    };
    copy: string;
    metrics: MetricItem[];
  };
  about: {
    eyebrow: string;
    title: string;
    accent: string;
    paragraphs: string[];
    cards: BoxItem[];
  };
  cloud: {
    eyebrow: string;
    title: string;
    copy: string;
    actions: {
      cluster: string;
      spread: string;
    };
    labels: Record<ClusterKey, string>;
    graphNodes: Record<ClusterKey, string[]>;
  };
  featured: {
    eyebrow: string;
    title: string;
    question: string;
    summary: string;
    stats: FeaturedStat[];
    toggle: {
      open: string;
      close: string;
    };
    detail: FeaturedArticle[];
    actions: LinkItem[];
  };
  tabs: {
    sectionEyebrow: string;
    title: string;
    accent: string;
    buttons: Array<{ id: PanelId; label: string }>;
    summaries: Record<PanelId, [string, string]>;
    method: BoxItem[];
    stack: BoxItem[];
    background: BoxItem[];
  };
  projects: ProjectItem[];
  notebookReports: NotebookReportItem[];
  contact: {
    eyebrow: string;
    title: string;
    accent: string;
    note: string;
    social: LinkItem[];
    form: {
      labels: {
        name: string;
        company: string;
        email: string;
        message: string;
      };
      placeholders: {
        name: string;
        company: string;
        email: string;
        message: string;
      };
      button: string;
      sending: string;
      sent: string;
      fallback: string;
    };
  };
}

export const homeContent: Record<'en' | 'pt', HomeContent> = {
  en: {
    lang: 'en',
    title: 'Luanda Rodrigues | Data Analyst',
    description: 'Portfolio of Luanda Rodrigues, a Brazilian data analyst working with BI, SQL, cloud analytics, machine learning, notebooks and decision-focused data products.',
    alternateHrefLang: 'pt-BR',
    alternateHref: '/pt/',
    topNav: [
      { label: 'About', href: '#about' },
      { label: 'Projects', href: '#work' },
      { label: 'Graph', href: '#method' },
      { label: 'Contact', href: '#contact' },
    ],
    languageSwitch: { label: 'PT-BR', href: '/pt/' },
    sidebar: {
      role: 'Data Analyst',
      intro: 'Brazilian data analyst connecting BI, SQL, cloud analytics, machine learning and decision-focused reporting.',
      graphLabel: 'live note cloud',
      links: [
        { label: 'Email', href: 'mailto:luandarodrigues30@gmail.com' },
        { label: 'GitHub', href: 'https://github.com/luandarod', external: true },
        { label: 'LinkedIn', href: 'https://www.linkedin.com/in/luanda-rodrigues', external: true },
        { label: 'Português', href: '/pt/' },
      ],
    },
    hero: {
      eyebrow: 'Data Analysis · BI · Cloud Analytics · ML',
      title: {
        before: 'Turning complex systems into ',
        accent: 'readable data.',
      },
      copy: 'I build analysis that connects SQL, BI, cloud tools, machine learning, notebooks and decision-focused communication.',
      metrics: [
        { value: '218 countries', label: 'WHO benchmark coverage inside the final country-year panel.' },
        { value: '5,567', label: 'Brazilian municipalities mapped for telemedicine opportunity and access gaps.' },
        { value: '13,785 rows', label: 'Analytical observations rebuilt inside the flagship health case.' },
      ],
    },
    about: {
      eyebrow: 'About / Trajectory',
      title: 'Engineering, healthcare and data inside the same ',
      accent: 'system.',
      paragraphs: [
        'My trajectory connects Biomedical Engineering, Hospital Management, public-health operations, clinical pharmacy workflows, KPI monitoring, marketing technology, leadership of 10 pharma and health media projects, and AI-assisted projects.',
        'I work with data as a way to read systems clearly: bottlenecks, service quality, operational pressure, decision risk and the trade-offs hidden inside complex routines.',
      ],
      cards: [
        { label: '01', title: 'Healthcare operations', text: 'Clinical pharmacy flows, public healthcare data and hospital routines with real operational impact.', cluster: 'health' },
        { label: '02', title: 'Decision intelligence', text: 'BI, KPI framing, analytical products and communication designed for practical action.', cluster: 'ops' },
        { label: '03', title: 'Technical stack', text: 'Python, SQL, Power BI, Looker Studio, BigQuery, Snowflake, machine learning, graph analysis and NLP.', cluster: 'models' },
        { label: '04', title: 'Brazilian context', text: 'Brazil-based professional available for remote work and open to relocation.', cluster: 'health' },
      ],
    },
    cloud: {
      eyebrow: 'Analytical Constellations',
      title: 'From dispersed signals to sharper decisions.',
      copy: 'The graph is the conceptual center of the portfolio: notes, methods and domains clustering around healthcare, models and operations instead of isolated projects.',
      actions: {
        cluster: 'View clusters',
        spread: 'Spread nodes',
      },
      labels: {
        health: 'Healthcare',
        models: 'Models & NLP',
        ops: 'BI & Operations',
      },
      graphNodes: {
        health: ['healthcare', 'public health', 'HC-UFU', 'EBSERH', 'clinical pharmacy', 'UBS', 'SUS', 'geodata'],
        models: ['machine learning', 'Scikit-learn', 'ROC-AUC', 'NLP', 'TF-IDF', 'reviews', 'risk'],
        ops: ['Power BI', 'Looker Studio', 'BigQuery', 'Snowflake', 'Copilot', 'SQL', 'dashboards', 'KPIs'],
      },
    },
    featured: {
      eyebrow: 'Featured case / Health analytics / Benchmark',
      title: 'Can public health data predict life expectancy differences?',
      question: 'WHO indicators explain life expectancy surprisingly well at country-year level, while the residuals still show where local context refuses to disappear.',
      summary: 'I rebuilt WHO public indicators into a country-year analytical panel, audited upstream quality, compared local model families and translated the outcome into a live report. The benchmark is strong, and the case keeps uncertainty visible instead of flattening everything into one score.',
      stats: [
        { label: 'Analytical rows', value: '13,785', text: 'Country-year observations rebuilt from WHO public indicators.' },
        { label: 'Coverage', value: '218', text: 'Countries and entities included in the final rebuilt panel.' },
        { label: 'Champion MAE', value: '0.110', text: 'TabPFN performance on the temporal holdout from 2015 onward.' },
        { label: 'Best local MAE', value: '0.243', text: 'Strongest fully trainable local benchmark inside the repository.' },
      ],
      toggle: {
        open: 'Open case',
        close: 'Close case',
      },
      detail: [
        { label: 'Question', title: 'What the case tested', text: 'The central question was whether WHO public-health indicators could explain observable life expectancy variation across countries without pretending the benchmark was the same thing as causality.' },
        { label: 'Build', title: 'How the system was assembled', text: 'The case combined WHO API ingestion, a rebuilt country-year panel, data-quality auditing, heavy local baselines, TabPFN comparison, residual analysis and a report layer designed for interpretation rather than spectacle.' },
        { label: 'Result', title: 'What emerged from the benchmark', text: 'Predictive performance stayed strong across model families. TabPFN led the final comparison, while Ridge remained a credible fully local benchmark on the same temporal split, which gave the result more analytical balance.' },
        { label: 'Decision value', title: 'Why this matters beyond the score', text: 'The project became useful because it leaves the residuals visible. Instead of selling certainty, it shows where public-health indicators travel well and where additional social or regional context still needs investigation.' },
      ],
      actions: [
        { label: 'Open live report', href: 'https://who-global-health-signals.vercel.app', external: true },
        { label: 'View repository', href: 'https://github.com/luandarod/who-global-health-signals', external: true },
      ],
    },
    tabs: {
      sectionEyebrow: 'Selected work',
      title: 'Featured case first, followed by a wider archive of complementary ',
      accent: 'projects and data products.',
      buttons: [
        { id: 'projects', label: 'Projects' },
        { id: 'notebooks', label: 'Notebook reports' },
        { id: 'methodtab', label: 'Method' },
        { id: 'stack', label: 'Stack' },
        { id: 'background', label: 'Background' },
      ],
      summaries: {
        projects: ['Projects', 'The WHO flagship case sits right above. These additional projects show how I work across healthcare, machine learning, SQL, graphs, data products and decision-focused communication.'],
        notebooks: ['Notebook reports', 'Smaller but deeper statistical studies, written as GitHub reports with charts, assumptions, uncertainty and reproducible checks.'],
        methodtab: ['Method', 'The portfolio follows a repeatable analytics workflow: frame the decision, audit the data, integrate sources, choose the right analytical lens, publish usable outputs and communicate limits clearly.'],
        stack: ['Stack', 'Tools and platforms used across the portfolio and recent coursework: Python, SQL, DuckDB, Power BI, Looker Studio, BigQuery, Snowflake, machine learning, graph analytics, NLP, Databricks-oriented architecture, public APIs and web publishing.'],
        background: ['Background', 'The career layer behind the projects: healthcare, Biomedical Engineering, Hospital Management, EBSERH/HC-UFU, marketing technology and leadership of pharma/health media projects.'],
      },
      method: [
        { label: '01', title: 'Frame the decision', text: 'Define the decision, audience, operational context and success metrics before choosing any technique.', cluster: 'health' },
        { label: '02', title: 'Audit and govern data', text: 'Check granularity, keys, duplicates, nulls, provenance and business rules before trusting the dataset.', cluster: 'health' },
        { label: '03', title: 'Model and integrate sources', text: 'Turn raw files or APIs into clean analytical layers, reusable features and comparable entities.', cluster: 'models' },
        { label: '04', title: 'Choose the analytical lens', text: 'Use BI, statistics, ML, NLP, graph methods or market-intelligence logic according to the decision at stake.', cluster: 'models' },
        { label: '05', title: 'Operationalize and publish', text: 'Package the work into dashboards, reports, case-study sites or interactive apps that people can actually use.', cluster: 'ops' },
        { label: '06', title: 'Interpret for action', text: 'Separate signal from noise and communicate recommendations, limits and trade-offs in a decision-ready way.', cluster: 'ops' },
      ],
      stack: [
        { label: 'Analysis', title: 'Python · Pandas · NumPy', text: 'Cleaning, exploration, feature engineering, missing-value handling and checks that make the dataset easier to trust.' },
        { label: 'SQL & Modeling', title: 'SQL · DuckDB · BigQuery', text: 'Analytical queries, joins, CTEs, semantic layers, KPI logic and datasets prepared for BI or notebooks.' },
        { label: 'BI & Dashboards', title: 'Power BI · Looker Studio · Copilot', text: 'Dashboards, KPI framing, report design and recent practice with AI-assisted BI workflows.' },
        { label: 'Cloud Data', title: 'Google Cloud · Snowflake · Databricks', text: 'Coursework and project work around warehouse thinking, lakehouse layers, public data ingestion and export pipelines.' },
        { label: 'Machine Learning', title: 'Scikit-learn · validation · benchmarking', text: 'Classification, temporal evaluation, ROC-AUC, model comparison and interpretable scoring.' },
        { label: 'Graphs & Text', title: 'NetworkX · TF-IDF · NLP', text: 'Relationship mapping, clustering, recommender logic and text-signal extraction.' },
      ],
      background: [
        { label: 'Healthcare', title: 'Hospital operations', text: 'Clinical pharmacy flows, KPIs, public data and decision support.' },
        { label: 'Education', title: 'Biomedical Engineering + Hospital Management', text: 'Systems thinking, healthcare technology and analytical foundations.' },
        { label: 'Public sector', title: 'EBSERH · 5th place', text: 'Brazilian public-healthcare context and operational hospital perspective.' },
        { label: 'Digital', title: 'Marketing technology & project leadership', text: 'Content, design, HTML email, scientific communication, automation and leadership across 10 pharma/health media projects.' },
        { label: 'Research', title: 'Non-degree visiting student — CIPE/UEPA', text: "Professional Master's Program in Surgery and Experimental Research since Sep 2026, researching a custom 3D bicycle model for track and training use; auditing status (non-degree), not a regular enrolled candidate." },
        { label: 'Certifications', title: 'Johns Hopkins · Snowflake · Google', text: 'Advanced Statistics for Data Science (Johns Hopkins), Snowflake Data Engineering, Google Project Management Professional Certificate, Digital Healthcare Informatics & AI (Illinois Tech).' },
      ],
    },
    projects: [
      {
        number: '01',
        metric: `${N.en.fila.pctRecente} of treated patients past the deadline`,
        title: 'The Queue Brazil Actually Measures',
        summary: `Brazil has promised a national SUS waiting-list panel since 2025 and still has not delivered one. But one queue has been measured case by case since 2013, because a law forced it: cancer. Law 12.732 gives 60 days between the pathology report and the start of treatment. This panel tracks that deadline across every municipality, and finds two things no official dashboard shows. Among patients who were treated, ${N.en.fila.pctRecente} started late in ${N.en.fila.anoRecente}. Two findings no official dashboard reports. The series appears to improve in 2018, but that is when a federal rule changed what the panel can see: before it, the panel mostly captured people who were diagnosed and treated, so the older, flatteringly complete series is the selected one and the two halves are not comparable. And passing the deadline is not a near miss: ${N.en.fila.pctCauda120} of late patients waited more than 120 days, double what the law allows.`,
        cluster: 'health',
        meta: [
          { label: 'Scope', title: '13 years, every municipality', text: `${N.en.fila.municipios} municipalities and ${N.en.fila.regioes} health regions, by patient residence, from the DATASUS oncology panel.` },
          { label: 'Finding', title: 'Delay inverts with severity', text: 'Early-stage cases exceed the deadline far more often than late-stage ones, so early detection is being spent on waiting.' },
          { label: 'Honesty', title: 'The missing records counted', text: `${N.en.fila.semRegistro} cases (${N.en.fila.pctSemRegistro}) carry no treatment record at all, so the published rate covers only those treated. For everyone diagnosed, the true share starting late sits between ${N.en.fila.piso} and ${N.en.fila.teto}, and the panel says so.` },
        ],
        metaLine: 'Public Health · Waiting Times · Oncology · Health Policy',
        actions: [
          { label: 'Open panel', href: '/dashboards/fila-oncologica/' },
          { label: 'Open repository', href: 'https://github.com/luandarod/luandarodrigues-portfolio/tree/main/pipelines/fila-oncologia', external: true },
        ],
      },
      {
        number: '02',
        metric: `${N.en.atlas.municipios} municipalities`,
        title: 'Measles Vaccination Gap Atlas',
        summary: 'Brazil has no endemic measles transmission, but herd protection is decided municipality by municipality. This atlas screens eight years of measles-mumps-rubella coverage across every Brazilian municipality and ranks where the gap to the 95% target accumulated. The finding that drives it: the first dose fell and partly recovered, while the second dose, the one that closes susceptibility, never did. A separate layer flags implausible records instead of ranking them blindly, because treating bad registration as a coverage gap produces the wrong priority list.',
        cluster: 'health',
        meta: [
          { label: 'Scope', title: 'Municipal coverage 2015-2022', text: 'First and second dose for 5,570 municipalities, from the DATASUS immunisation coverage base.' },
          { label: 'Method', title: 'Lexicographic screening', text: 'Accumulated gap to target, then dose continuity, then recent decline, with no weighted score hiding the trade-offs.' },
          { label: 'Decision value', title: 'Where to look first', text: 'Orders municipalities for active-search review and separates genuine gaps from registration failures.' },
        ],
        metaLine: 'Public Health · Immunisation · Municipal Screening · Data Quality',
        actions: [
          { label: 'Open atlas', href: '/dashboards/atlas-vacinacao-sarampo-brasil/' },
          { label: 'Open repository', href: 'https://github.com/luandarod/atlas-vacinacao-sarampo-brasil', external: true },
        ],
      },
      {
        number: '03',
        metric: '381 foods catalogued',
        title: 'Pode Comer?',
        summary: 'A live bilingual web app that answers a narrow, high-stakes question: is this specific Brazilian food safe for someone with a given allergy or intolerance? Instead of rigid category rules, every entry ties its risk reading to a graded, DOI-verified source, covering 13 allergy and intolerance profiles from anaphylaxis-risk allergens to lactose and FODMAP. It ships as a fast, installable PWA people use for real grocery-aisle decisions.',
        cluster: 'health',
        meta: [
          { label: 'Scope', title: 'Food safety lookup', text: '381 foods and preparations, 675 search aliases and 13 allergy/intolerance profiles, in Portuguese and English.' },
          { label: 'Method', title: 'React + evidence pipeline', text: 'TypeScript/React PWA with a DOI-verified bibliography and a data-governance process that adds or updates risk data without silently changing existing readings.' },
          { label: 'Decision value', title: 'Everyday safety', text: 'Lets someone with an allergy or intolerance decide in seconds whether a specific food is safe for them, with the evidence one click away.' },
        ],
        metaLine: 'Consumer Health App · Food Safety · Evidence-Based · PT/EN',
        actions: [
          { label: 'Open app', href: 'https://podecomer.app.br', external: true },
        ],
      },
      {
        number: '04',
        metric: '5,567 municipalities',
        title: 'Brazil Telemedicine Access Atlas',
        summary: 'This atlas asks where telemedicine can expand access in Brazil by combining UBS coverage, census-sector population origins, pharmacies, Farmácia Popular, APS coverage, digital readiness and spatial access layers. It separates broad national opportunity from conservative pharmacy-assisted pilots, while keeping insufficient-evidence municipalities outside the ranking.',
        cluster: 'health',
        meta: [
          { label: 'Scope', title: 'National access atlas', text: 'Municipalities, UBS, pharmacies, Farmácia Popular, APS indicators and IBGE 2022 census-sector origins.' },
          { label: 'Method', title: 'Spatial scoring', text: 'Population-weighted origins, geodesic distances, routed validation, evidence grades and audit trail.' },
          { label: 'Decision value', title: 'Telemedicine targeting', text: 'Prioritizes municipalities for telemedicine positioning while separating data-review cases.' },
        ],
        metaLine: 'Health Analytics · Telemedicine · Spatial Access · Public Data',
        actions: [
          { label: 'Open atlas', href: '/dashboards/ubs-healthcare-mapping/' },
          { label: 'Open repository', href: 'https://github.com/luandarod/ubs-healthcare-mapping', external: true },
        ],
      },
      {
        number: '05',
        metric: '918 observations',
        title: 'Heart Disease Risk Prediction',
        summary: 'This model shows how structured clinical variables can support earlier risk interpretation without pretending to automate diagnosis. With 918 observations and 11 predictors, I compared performance across the main validation metrics, framed the model as analytical support for triage, and made the limits explicit so the result stays useful, cautious and clinically interpretable.',
        cluster: 'models',
        meta: [
          { label: 'Scope', title: 'Clinical data', text: 'Age, symptoms, blood pressure, cholesterol, ECG, angina and ST slope.' },
          { label: 'Method', title: 'Responsible ML', text: 'Validation, ROC-AUC, F1-score, confusion matrix and interpretation.' },
          { label: 'Decision value', title: 'Triage', text: 'Supports prioritization with clinical caution and ethical limits.' },
        ],
        metaLine: 'Machine Learning · Clinical Risk · Scikit-learn · Responsible ML',
        actions: [
          { label: 'Open panel', href: '/dashboards/heart-disease-risk-prediction/' },
          { label: 'Open repository', href: 'https://github.com/luandarod/heart-disease-risk-prediction', external: true },
        ],
      },
      {
        number: '06',
        metric: 'Workforce planning layer',
        title: 'Workforce & Labor Market Intelligence',
        summary: 'This project turns fragmented workforce signals into a decision-ready view of retention pressure, labor-market tension and hiring risk. I structured internal people data with external context, KPI logic and interactive filters so the final product can help teams identify where cost, churn risk and talent scarcity converge instead of reading HR metrics in isolation.',
        cluster: 'ops',
        meta: [
          { label: 'Scope', title: 'Analytical product', text: 'People data, external context, retention pressure and a BI-ready semantic layer.' },
          { label: 'Method', title: 'DuckDB + SQL + filters', text: 'Modeled exports, KPI logic, risk framing and an interactive page inside the portfolio.' },
          { label: 'Decision value', title: 'Retention priority', text: 'Shows where risk, cost and labor pressure move together in a cleaner dashboard-style view.' },
        ],
        metaLine: 'People Analytics · BI Product · Dashboard Design · Workforce Planning',
        actions: [
          { label: 'Open panel', href: '/workforce-intelligence' },
          { label: 'Open repository', href: 'https://github.com/luandarod/workforce-labor-market-intelligence-bi-suite', external: true },
        ],
      },
      {
        number: '07',
        metric: 'Lakehouse + app',
        title: 'Crypto Market Intelligence Lakehouse',
        summary: 'This platform turns crypto market signals into an analytical product that ranks which assets and narratives deserve attention. I structured public spot, derivatives and on-chain data through a Databricks-oriented bronze-silver-gold flow, then published both a case-study layer and a separate interactive app from the same curated output.',
        cluster: 'ops',
        meta: [
          { label: 'Scope', title: 'Lakehouse + app', text: 'Case-study surface, interactive asset explorer and a public snapshot fed by the same analytical pipeline.' },
          { label: 'Method', title: 'Python + medallion flow', text: 'Public APIs, bronze-silver-gold layers, feature engineering, export automation and interactive publishing.' },
          { label: 'Decision value', title: 'Market attention', text: 'Shows where narrative rotation, derivatives positioning and asset-level signals concentrate attention.' },
        ],
        metaLine: 'Databricks · Market Intelligence · Crypto Analytics · Data Product',
        actions: [
          { label: 'Open panel', href: 'https://crypto-market-intelligence-lakehous.vercel.app', external: true },
          { label: 'Open repository', href: 'https://github.com/luandarod/crypto-market-intelligence-lakehouse', external: true },
        ],
      },
      {
        number: '08',
        metric: '99,441 orders',
        title: 'Brazilian E-Commerce Delivery Experience',
        summary: 'This analysis reveals where logistics friction becomes customer dissatisfaction and which parts of the purchase journey most affect the final experience. Using 99,441 orders plus delivery, freight, seller and review data, I built an operational reading of delays, category behavior and payment patterns so the case supports action on service quality rather than only descriptive reporting.',
        cluster: 'ops',
        meta: [
          { label: 'Scope', title: 'Orders and reviews', text: 'Orders, items, sellers, payments, freight, reviews and delivery events.' },
          { label: 'Method', title: 'SQL + features', text: 'Joins, delay variables, review score, seller and category cuts, plus KPI framing.' },
          { label: 'Decision value', title: 'Experience', text: 'Shows where logistics friction affects customer satisfaction.' },
        ],
        metaLine: 'SQL · Logistics · Customer Experience · Operational Analytics',
        actions: [
          { label: 'Open panel', href: '/dashboards/olist-delivery-experience-analytics/' },
          { label: 'Open repository', href: 'https://github.com/luandarod/olist-delivery-experience-analytics', external: true },
        ],
      },
      {
        number: '09',
        metric: '22,393 films',
        title: 'CineGraph Network Intelligence',
        summary: 'This project shows how graph structure and text signals can turn entertainment data into recommendation logic, discovery paths and cluster insight. I connected films, series, cast relationships and review language into a single analytical network, then used NetworkX and NLP techniques to expose collaboration patterns, thematic proximity and new ways to interpret recommendation behavior beyond simple metadata matching.',
        cluster: 'models',
        meta: [
          { label: 'Scope', title: 'Graph data', text: '22,393 films, 15,562 series, 58,393 people and review records.' },
          { label: 'Method', title: 'NetworkX + NLP', text: 'Graph modeling, collaboration links, TF-IDF and text-signal interpretation.' },
          { label: 'Decision value', title: 'Recommendation', text: 'Supports discovery, clustering and recommendation logic.' },
        ],
        metaLine: 'NetworkX · NLP · Graphs · Recommender Systems',
        actions: [
          { label: 'Open panel', href: 'https://cinegraph-network-intelligence-lcsr.streamlit.app/', external: true },
          { label: 'Open repository', href: 'https://github.com/luandarod/cinegraph-network-intelligence', external: true },
        ],
      },
    ],
    notebookReports: [
      {
        theme: 'Bayesian pharmacovigilance',
        title: 'GLP-1 Bayesian Pharmacovigilance',
        result: 'Using openFDA/FAERS, the report compares Semaglutide and Tirzepatide with a Beta-Binomial model. The point is not clinical causality, but a careful statistical signal around serious reports and reporting bias.',
        methods: ['openFDA/FAERS', 'Beta-Binomial', 'Posterior intervals'],
        href: 'https://github.com/luandarod/projectsforjupyternotebook/tree/main/notebooks/glp1-bayesian-farmacovigilancia',
        linkLabel: 'Open report',
      },
      {
        theme: 'Causal inference',
        title: 'Remote Work Salary Premium',
        result: 'The raw remote salary gap shrinks after adjustment: AIPW estimates an average premium of 2.4%, with an interval from -8.2% to 14.2%. The result is mostly a lesson about selection, confounding and uncertainty.',
        methods: ['AIPW', 'DML', 'Propensity score'],
        href: 'https://github.com/luandarod/projectsforjupyternotebook/tree/main/notebooks/remote-work-salary-causal-inference',
        linkLabel: 'Open report',
      },
      {
        theme: 'Financial time series',
        title: 'Crypto Market Regime Detection',
        result: 'With recent Binance BTC/ETH data, the notebook separates market regimes using Gaussian mixtures, BIC selection and a holdout check. The report looks at volatility, drawdown and regime stability.',
        methods: ['Binance API', 'GMM', 'BIC + holdout'],
        href: 'https://github.com/luandarod/projectsforjupyternotebook/tree/main/notebooks/crypto-market-regime-detection',
        linkLabel: 'Open report',
      },
      {
        theme: 'Applied macroeconomics',
        title: 'Brazil Inflation & Monetary Regimes',
        result: 'With BCB/SGS series from 2002 to 2026, the project finds 4 regimes by BIC and reads inflation, Selic, exchange rate and real rates alongside literature on pass-through and inflation targeting.',
        methods: ['BCB/SGS', 'GMM', 'Literature review'],
        href: 'https://github.com/luandarod/projectsforjupyternotebook/tree/main/notebooks/brazil-inflation-monetary-regimes',
        linkLabel: 'Open report',
      },
    ],
    contact: {
      eyebrow: 'Contact',
      title: 'Let\'s connect data, operations and ',
      accent: 'decisions.',
      note: 'Send a structured message directly from here. The form forwards it to my inbox.',
      social: [
        { label: 'GitHub', href: 'https://github.com/luandarod', external: true },
        { label: 'LinkedIn', href: 'https://www.linkedin.com/in/luanda-rodrigues', external: true },
      ],
      form: {
        labels: {
          name: 'Name',
          company: 'Company',
          email: 'Email',
          message: 'Message',
        },
        placeholders: {
          name: 'Your name',
          company: 'Company or organization',
          email: 'you@email.com',
          message: 'What would you like to discuss?',
        },
        button: 'Send message',
        sending: 'Sending...',
        sent: 'Sent',
        fallback: 'Try email instead',
      },
    },
  },
  pt: {
    lang: 'pt-BR',
    title: 'Luanda Rodrigues | Analista de Dados',
    description: 'Portfólio de Luanda Rodrigues, analista de dados brasileira que trabalha com BI, SQL, cloud analytics, machine learning, notebooks e produtos de dados para decisão.',
    alternateHrefLang: 'en',
    alternateHref: '/',
    topNav: [
      { label: 'Sobre', href: '#about' },
      { label: 'Projetos', href: '#work' },
      { label: 'Grafo', href: '#method' },
      { label: 'Contato', href: '#contact' },
    ],
    languageSwitch: { label: 'EN', href: '/' },
    sidebar: {
      role: 'Analista de Dados',
      intro: 'Analista de dados brasileira conectando BI, SQL, cloud analytics, machine learning e reports para decisão.',
      graphLabel: 'nuvem viva de notas',
      links: [
        { label: 'Email', href: 'mailto:luandarodrigues30@gmail.com' },
        { label: 'GitHub', href: 'https://github.com/luandarod', external: true },
        { label: 'LinkedIn', href: 'https://www.linkedin.com/in/luanda-rodrigues', external: true },
        { label: 'English', href: '/' },
      ],
    },
    hero: {
      eyebrow: 'Data Analysis · BI · Cloud Analytics · ML',
      title: {
        before: 'Transformando sistemas complexos em ',
        accent: 'dados legíveis.',
      },
      copy: 'Construo análises que conectam SQL, BI, cloud tools, machine learning, notebooks e comunicação orientada à decisão.',
      metrics: [
        { value: '218 países', label: 'Cobertura do benchmark da OMS dentro do painel país-ano final.' },
        { value: '5.567', label: 'Municípios brasileiros mapeados para oportunidade de telemedicina e gaps de acesso.' },
        { value: '13.785 linhas', label: 'Observações analíticas reconstruídas no case principal de saúde.' },
      ],
    },
    about: {
      eyebrow: 'Sobre / Trajetória',
      title: 'Engenharia, saúde e dados no mesmo ',
      accent: 'sistema.',
      paragraphs: [
        'Minha trajetória conecta Engenharia Biomédica, Gestão Hospitalar, operações em saúde pública, fluxos de farmácia clínica, monitoramento de KPIs, marketing technology, liderança de 10 projetos de mídia para pharma/health e projetos apoiados por IA.',
        'Trabalho com dados como forma de ler sistemas com clareza: gargalos, qualidade de serviço, pressão operacional, risco decisório e trade-offs escondidos em rotinas complexas.',
      ],
      cards: [
        { label: '01', title: 'Operações em saúde', text: 'Fluxos de farmácia clínica, dados públicos de saúde e rotinas hospitalares com impacto operacional real.', cluster: 'health' },
        { label: '02', title: 'Inteligência para decisão', text: 'BI, enquadramento de KPIs, produtos analíticos e comunicação desenhada para ação prática.', cluster: 'ops' },
        { label: '03', title: 'Stack técnica', text: 'Python, SQL, Power BI, Looker Studio, BigQuery, Snowflake, machine learning, análise de grafos e NLP.', cluster: 'models' },
        { label: '04', title: 'Contexto brasileiro', text: 'Profissional brasileira disponível para trabalho remoto e aberta à relocação.', cluster: 'health' },
      ],
    },
    cloud: {
      eyebrow: 'Constelações Analíticas',
      title: 'De sinais dispersos a decisões mais nítidas.',
      copy: 'O grafo é o centro conceitual do portfólio: notas, métodos e domínios agrupados em torno de saúde, modelos e operações, em vez de projetos isolados.',
      actions: {
        cluster: 'Ver clusters',
        spread: 'Espalhar nós',
      },
      labels: {
        health: 'Saúde',
        models: 'Modelos & NLP',
        ops: 'BI & Operações',
      },
      graphNodes: {
        health: ['saúde', 'saúde pública', 'HC-UFU', 'EBSERH', 'farmácia clínica', 'UBS', 'SUS', 'geodados'],
        models: ['machine learning', 'Scikit-learn', 'ROC-AUC', 'NLP', 'TF-IDF', 'reviews', 'risco'],
        ops: ['Power BI', 'Looker Studio', 'BigQuery', 'Snowflake', 'Copilot', 'SQL', 'dashboards', 'KPIs'],
      },
    },
    featured: {
      eyebrow: 'Case em destaque / Health analytics / Benchmark',
      title: 'Dados públicos de saúde conseguem prever diferenças de expectativa de vida?',
      question: 'Os indicadores da OMS explicam diferenças de expectativa de vida de forma surpreendentemente forte em nível país-ano, enquanto os resíduos ainda mostram onde o contexto local insiste em aparecer.',
      summary: 'Reconstruí indicadores públicos da OMS em um painel analítico país-ano, auditei a qualidade upstream, comparei famílias locais de modelos e transformei o resultado em um relatório ao vivo. O benchmark é forte, e o case mantém a incerteza visível em vez de escondê-la atrás de uma única métrica.',
      stats: [
        { label: 'Linhas analíticas', value: '13.785', text: 'Observações país-ano reconstruídas a partir de indicadores públicos da OMS.' },
        { label: 'Cobertura', value: '218', text: 'Países e entidades incluídos no painel final reconstruído.' },
        { label: 'MAE campeão', value: '0,110', text: 'Desempenho do TabPFN no holdout temporal a partir de 2015.' },
        { label: 'Melhor MAE local', value: '0,243', text: 'Melhor benchmark totalmente treinável dentro do próprio repositório.' },
      ],
      toggle: {
        open: 'Abrir case',
        close: 'Fechar case',
      },
      detail: [
        { label: 'Pergunta', title: 'O que o case testou', text: 'A pergunta central era se indicadores públicos de saúde da OMS conseguem explicar a variação observável de expectativa de vida entre países sem fingir que benchmark é a mesma coisa que causalidade.' },
        { label: 'Construção', title: 'Como o sistema foi montado', text: 'O case combinou ingestão via API da OMS, reconstrução do painel país-ano, auditoria de qualidade, baselines locais pesados, comparação com TabPFN, leitura de resíduos e uma camada de relatório desenhada para interpretação, não para espetáculo.' },
        { label: 'Resultado', title: 'O que emergiu do benchmark', text: 'O desempenho permaneceu forte em famílias diferentes de modelos. O TabPFN liderou o comparativo final, enquanto Ridge ficou como benchmark local totalmente reproduzível no mesmo corte temporal, o que dá mais equilíbrio à conclusão.' },
        { label: 'Valor decisório', title: 'Por que isso importa além do score', text: 'O projeto fica útil porque deixa os resíduos visíveis. Em vez de vender certeza, ele mostra onde indicadores públicos de saúde funcionam bem como sinal comparativo e onde ainda é preciso investigar contexto social, regional e institucional.' },
      ],
      actions: [
        { label: 'Abrir relatório ao vivo', href: 'https://who-global-health-signals.vercel.app', external: true },
        { label: 'Ver repositório', href: 'https://github.com/luandarod/who-global-health-signals', external: true },
      ],
    },
    tabs: {
      sectionEyebrow: 'Trabalhos selecionados',
      title: 'Case principal primeiro, depois um arquivo ampliado de projetos ',
      accent: 'complementares e produtos de dados.',
      buttons: [
        { id: 'projects', label: 'Projetos' },
        { id: 'notebooks', label: 'Notebooks' },
        { id: 'methodtab', label: 'Método' },
        { id: 'stack', label: 'Stack' },
        { id: 'background', label: 'Background' },
      ],
      summaries: {
        projects: ['Projetos', 'O case principal da OMS está logo acima. Estes outros projetos mostram como eu trabalho com saúde, machine learning, SQL, grafos, produtos de dados e comunicação orientada à decisão.'],
        notebooks: ['Reports em notebooks', 'Estudos estatísticos menores, mas mais densos, escritos como reports no GitHub com gráficos, premissas, incerteza e checagens reprodutíveis.'],
        methodtab: ['Método', 'O portfólio segue um fluxo analítico repetível: enquadrar a decisão, auditar os dados, integrar fontes, escolher a lente analítica certa, publicar outputs úteis e comunicar limites com clareza.'],
        stack: ['Stack', 'Ferramentas e plataformas usadas no portfólio e reforçadas pelos cursos recentes: Python, SQL, DuckDB, Power BI, Looker Studio, BigQuery, Snowflake, machine learning, grafos, NLP, arquitetura orientada a Databricks, APIs públicas e publicação web.'],
        background: ['Background', 'A camada de trajetória por trás dos projetos: saúde, Engenharia Biomédica, Gestão Hospitalar, EBSERH/HC-UFU, marketing technology e liderança de projetos de mídia para pharma/health.'],
      },
      method: [
        { label: '01', title: 'Enquadrar a decisão', text: 'Defino a decisão, a audiência, o contexto operacional e as métricas de sucesso antes de escolher qualquer técnica.', cluster: 'health' },
        { label: '02', title: 'Auditar e governar os dados', text: 'Checo granularidade, chaves, duplicatas, nulos, proveniência e regras de negócio antes de confiar no dataset.', cluster: 'health' },
        { label: '03', title: 'Modelar e integrar fontes', text: 'Transformo arquivos brutos ou APIs em camadas analíticas limpas, features reutilizáveis e entidades comparáveis.', cluster: 'models' },
        { label: '04', title: 'Escolher a lente analítica', text: 'Uso BI, estatística, ML, NLP, grafos ou lógica de market intelligence de acordo com a decisão em jogo.', cluster: 'models' },
        { label: '05', title: 'Operacionalizar e publicar', text: 'Empacoto o trabalho em dashboards, relatórios, case-study sites ou apps interativos que as pessoas realmente consigam usar.', cluster: 'ops' },
        { label: '06', title: 'Interpretar para ação', text: 'Separo sinal de ruído e comunico recomendações, limites e trade-offs de forma pronta para decisão.', cluster: 'ops' },
      ],
      stack: [
        { label: 'Análise', title: 'Python · Pandas · NumPy', text: 'Limpeza, exploração, feature engineering, tratamento de valores ausentes e checagens que deixam a base mais confiável.' },
        { label: 'SQL & Modelagem', title: 'SQL · DuckDB · BigQuery', text: 'Consultas analíticas, joins, CTEs, camadas semânticas, lógica de KPI e datasets prontos para BI ou notebooks.' },
        { label: 'BI & Dashboards', title: 'Power BI · Looker Studio · Copilot', text: 'Dashboards, enquadramento de KPIs, desenho de reports e prática recente com fluxos de BI apoiados por IA.' },
        { label: 'Cloud Data', title: 'Google Cloud · Snowflake · Databricks', text: 'Cursos e projetos ligados a warehouse thinking, camadas lakehouse, ingestão de dados públicos e pipelines de export.' },
        { label: 'Machine Learning', title: 'Scikit-learn · validação · benchmarking', text: 'Classificação, avaliação temporal, ROC-AUC, comparação de modelos e scoring interpretável.' },
        { label: 'Grafos & Texto', title: 'NetworkX · TF-IDF · NLP', text: 'Mapeamento de relações, clusterização, lógica de recomendação e extração de sinais de texto.' },
      ],
      background: [
        { label: 'Saúde', title: 'Operações hospitalares', text: 'Fluxos de farmácia clínica, KPIs, dados públicos e apoio à decisão.' },
        { label: 'Formação', title: 'Engenharia Biomédica + Gestão Hospitalar', text: 'Visão sistêmica, tecnologia em saúde e base analítica.' },
        { label: 'Setor público', title: 'EBSERH · 5º lugar', text: 'Contexto brasileiro de saúde pública e perspectiva hospitalar operacional.' },
        { label: 'Digital', title: 'Marketing technology & liderança de projetos', text: 'Conteúdo, design, HTML email, comunicação científica, automação e liderança em 10 projetos de mídia para pharma/health.' },
        { label: 'Pesquisa', title: 'Aluna especial — CIPE/UEPA', text: 'Mestrado Profissional em Cirurgia e Pesquisa Experimental desde set/2026, pesquisando um modelo 3D exclusivo de bicicleta para pista e treino; status de aluna especial, sem matrícula regular.' },
        { label: 'Certificações', title: 'Johns Hopkins · Snowflake · Google', text: 'Advanced Statistics for Data Science (Johns Hopkins), Snowflake Data Engineering, Google Project Management Professional Certificate, Digital Healthcare Informatics & AI (Illinois Tech).' },
      ],
    },
    projects: [
      {
        number: '01',
        metric: `${N.pt.fila.pctRecente} dos tratados fora do prazo`,
        title: 'A Fila que o Brasil Realmente Mede',
        summary: `O painel nacional de filas do SUS foi prometido em 2025, depois para o fim de 2026, e não saiu. Mas uma fila o país mede caso a caso desde 2013, porque uma lei obrigou: a do câncer. A Lei 12.732 dá 60 dias entre o laudo patológico e o início do tratamento. Este painel acompanha esse prazo em todos os municípios e encontra duas coisas que nenhum painel oficial mostra. Entre quem chegou a ser tratado, ${N.pt.fila.pctRecente} começou fora do prazo em ${N.pt.fila.anoRecente}. Dois achados que nenhum painel oficial mostra. A série parece melhorar em 2018, mas é quando uma portaria muda o que o painel consegue enxergar: antes dela ele captava sobretudo quem foi diagnosticado e tratado, então a série antiga, de aparência mais completa, é a mais selecionada, e as duas metades não se comparam. E passar do prazo não é quase chegar: ${N.pt.fila.pctCauda120} dos atrasados esperaram mais de 120 dias, o dobro do que a lei permite.`,
        cluster: 'health',
        meta: [
          { label: 'Escopo', title: '13 anos, todos os municípios', text: `${N.pt.fila.municipios} municípios e ${N.pt.fila.regioes} regiões de saúde, por residência do paciente, a partir do Painel-Oncologia do DATASUS.` },
          { label: 'Achado', title: 'A espera inverte com a gravidade', text: 'Casos iniciais passam do prazo com muito mais frequência que avançados, então a detecção precoce está sendo gasta na espera.' },
          { label: 'Honestidade', title: 'O que falta, contado', text: `${N.pt.fila.semRegistro} casos (${N.pt.fila.pctSemRegistro}) não têm registro de tratamento, então o número publicado cobre só quem foi tratado. Para todos os diagnosticados, a parcela fora do prazo fica entre ${N.pt.fila.piso} e ${N.pt.fila.teto}, e a página diz isso.` },
        ],
        metaLine: 'Saúde pública · Tempo de espera · Oncologia · Política de saúde',
        actions: [
          { label: 'Abrir painel', href: '/dashboards/fila-oncologica/' },
          { label: 'Abrir repositório', href: 'https://github.com/luandarod/luandarodrigues-portfolio/tree/main/pipelines/fila-oncologia', external: true },
        ],
      },
      {
        number: '02',
        metric: `${N.pt.atlas.municipios} municípios`,
        title: 'Atlas de Lacunas Vacinais do Sarampo',
        summary: 'O Brasil segue sem circulação endêmica de sarampo, mas a proteção coletiva se decide município a município. Este atlas faz a triagem de oito anos de cobertura de tríplice viral em todos os municípios brasileiros e ordena onde a lacuna até a meta de 95% se acumulou. O achado que organiza o painel: a primeira dose caiu e se recuperou em parte, enquanto a segunda, que é a que fecha a suscetibilidade, não se recuperou. Uma camada à parte sinaliza registro implausível em vez de ranqueá-lo às cegas, porque tratar falha de registro como lacuna de cobertura produz a lista de prioridade errada.',
        cluster: 'health',
        meta: [
          { label: 'Escopo', title: 'Cobertura municipal 2015-2022', text: 'Primeira e segunda dose em 5.570 municípios, a partir da base de cobertura do DATASUS.' },
          { label: 'Método', title: 'Triagem lexicográfica', text: 'Déficit acumulado até a meta, depois continuidade do esquema, depois queda recente, sem escore ponderado escondendo as trocas.' },
          { label: 'Valor decisório', title: 'Onde olhar primeiro', text: 'Ordena municípios para revisão e busca ativa, separando lacuna real de falha de registro.' },
        ],
        metaLine: 'Saúde pública · Imunização · Triagem municipal · Qualidade do dado',
        actions: [
          { label: 'Abrir atlas', href: '/dashboards/atlas-vacinacao-sarampo-brasil/' },
          { label: 'Abrir repositório', href: 'https://github.com/luandarod/atlas-vacinacao-sarampo-brasil', external: true },
        ],
      },
      {
        number: '03',
        metric: '381 alimentos catalogados',
        title: 'Pode Comer?',
        summary: 'Um app bilíngue ao vivo que responde uma pergunta estreita e de alto risco: esse alimento específico é seguro para quem tem determinada alergia ou intolerância? Em vez de regras rígidas por categoria, cada item liga sua leitura de risco a uma fonte graduada e verificada por DOI, cobrindo 13 perfis de alergia e intolerância, de alérgenos com risco de anafilaxia até lactose e FODMAP. Roda como um PWA rápido e instalável que as pessoas usam de verdade no corredor do mercado.',
        cluster: 'health',
        meta: [
          { label: 'Escopo', title: 'Consulta de segurança alimentar', text: '381 alimentos e preparações, 675 sinônimos de busca e 13 perfis de alergia/intolerância, em português e inglês.' },
          { label: 'Método', title: 'React + pipeline de evidências', text: 'PWA em TypeScript/React com bibliografia verificada por DOI e um processo de governança de dados que adiciona ou atualiza risco sem alterar leituras existentes silenciosamente.' },
          { label: 'Valor decisório', title: 'Segurança no dia a dia', text: 'Ajuda quem tem alergia ou intolerância a decidir em segundos se um alimento específico é seguro, com a evidência a um clique.' },
        ],
        metaLine: 'Health Tech · Segurança Alimentar · Baseado em Evidências · PT/EN',
        actions: [
          { label: 'Abrir app', href: 'https://podecomer.app.br', external: true },
        ],
      },
      {
        number: '04',
        metric: '5.567 municípios',
        title: 'Atlas Nacional de Telemedicina e Acesso Territorial',
        summary: 'Este atlas pergunta onde a telemedicina pode ampliar acesso no Brasil, combinando cobertura de UBS, origens populacionais por setores censitários, farmácias, Farmácia Popular, cobertura APS, prontidão digital e camadas de acesso espacial. Ele separa a oportunidade nacional ampla do piloto conservador em farmácias e mantém municípios com evidência insuficiente fora do ranking.',
        cluster: 'health',
        meta: [
          { label: 'Escopo', title: 'Atlas nacional de acesso', text: 'Municípios, UBS, farmácias, Farmácia Popular, indicadores APS e setores censitários IBGE 2022.' },
          { label: 'Método', title: 'Score espacial', text: 'Origens população-ponderadas, distâncias geodésicas, validação por rotas, graus de evidência e trilha de auditoria.' },
          { label: 'Valor decisório', title: 'Alvos de telemedicina', text: 'Prioriza municípios para posicionamento de telemedicina e separa casos que exigem revisão de dados.' },
        ],
        metaLine: 'Health Analytics · Telemedicina · Acesso espacial · Dados públicos',
        actions: [
          { label: 'Abrir atlas', href: '/dashboards/ubs-healthcare-mapping/' },
          { label: 'Abrir repositório', href: 'https://github.com/luandarod/ubs-healthcare-mapping', external: true },
        ],
      },
      {
        number: '05',
        metric: '918 observações',
        title: 'Predição de Risco de Doença Cardíaca',
        summary: 'Este modelo mostra como variáveis clínicas estruturadas podem apoiar interpretação precoce de risco sem fingir automatizar diagnóstico. Com 918 observações e 11 preditores, comparei desempenho nas principais métricas de validação, enquadrei o modelo como suporte analítico para triagem e deixei os limites explícitos para que o resultado permaneça útil, cauteloso e clinicamente interpretável.',
        cluster: 'models',
        meta: [
          { label: 'Escopo', title: 'Dados clínicos', text: 'Idade, sintomas, pressão arterial, colesterol, ECG, angina e inclinação de ST.' },
          { label: 'Método', title: 'ML responsável', text: 'Validação, ROC-AUC, F1-score, matriz de confusão e interpretação.' },
          { label: 'Valor decisório', title: 'Triagem', text: 'Apoia priorização com cautela clínica e limites éticos.' },
        ],
        metaLine: 'Machine Learning · Clinical Risk · Scikit-learn · Responsible ML',
        actions: [
          { label: 'Abrir painel', href: '/dashboards/heart-disease-risk-prediction/' },
          { label: 'Abrir repositório', href: 'https://github.com/luandarod/heart-disease-risk-prediction', external: true },
        ],
      },
      {
        number: '06',
        metric: 'Camada de workforce planning',
        title: 'Workforce & Labor Market Intelligence',
        summary: 'Este projeto transforma sinais dispersos de workforce em uma leitura acionável sobre pressão de retenção, tensão de mercado e risco de contratação. Estruturei dados internos de pessoas com contexto externo, lógica de KPI e filtros interativos para que o produto final ajude equipes a identificar onde custo, risco de saída e escassez de talento se concentram, em vez de ler métricas de RH de forma isolada.',
        cluster: 'ops',
        meta: [
          { label: 'Escopo', title: 'Produto analítico', text: 'Dados de pessoas, contexto externo, pressão de retenção e camada semântica pronta para BI.' },
          { label: 'Método', title: 'DuckDB + SQL + filtros', text: 'Exports modelados, lógica de KPI, enquadramento de risco e uma página interativa dentro do portfólio.' },
          { label: 'Valor decisório', title: 'Prioridade de retenção', text: 'Mostra onde risco, custo e pressão de mercado andam juntos em uma leitura mais limpa de painel.' },
        ],
        metaLine: 'People Analytics · BI Product · Dashboard Design · Workforce Planning',
        actions: [
          { label: 'Abrir painel', href: '/pt/workforce-intelligence' },
          { label: 'Abrir repositório', href: 'https://github.com/luandarod/workforce-labor-market-intelligence-bi-suite', external: true },
        ],
      },
      {
        number: '07',
        metric: 'Lakehouse + app',
        title: 'Crypto Market Intelligence Lakehouse',
        summary: 'Esta plataforma transforma sinais de mercado cripto em um produto analítico que destaca quais ativos e narrativas merecem atenção. Estruturei dados públicos de spot, derivativos e on-chain em um fluxo bronze-silver-gold orientado a Databricks, e depois publiquei tanto uma camada de case study quanto um app interativo separado a partir do mesmo output curado.',
        cluster: 'ops',
        meta: [
          { label: 'Escopo', title: 'Lakehouse + app', text: 'Camada de case study, asset explorer interativo e snapshot público alimentado pelo mesmo pipeline analítico.' },
          { label: 'Método', title: 'Python + fluxo medallion', text: 'APIs públicas, camadas bronze-silver-gold, feature engineering, automação de export e publicação interativa.' },
          { label: 'Valor decisório', title: 'Atenção de mercado', text: 'Mostra onde rotação de narrativas, posicionamento em derivativos e sinais por ativo concentram atenção.' },
        ],
        metaLine: 'Databricks · Market Intelligence · Crypto Analytics · Data Product',
        actions: [
          { label: 'Abrir painel', href: 'https://crypto-market-intelligence-lakehous.vercel.app/?lang=pt-BR', external: true },
          { label: 'Abrir repositório', href: 'https://github.com/luandarod/crypto-market-intelligence-lakehouse', external: true },
        ],
      },
      {
        number: '08',
        metric: '99.441 pedidos',
        title: 'Experiência de Entrega no E-Commerce Brasileiro',
        summary: 'Esta análise revela onde o atrito logístico se transforma em insatisfação do cliente e quais partes da jornada de compra mais afetam a experiência final. Com 99.441 pedidos e dados de entrega, frete, sellers e reviews, construí uma leitura operacional de atrasos, comportamento por categoria e padrões de pagamento para apoiar ação sobre qualidade de serviço.',
        cluster: 'ops',
        meta: [
          { label: 'Escopo', title: 'Pedidos e reviews', text: 'Pedidos, itens, sellers, pagamentos, frete, reviews e eventos de entrega.' },
          { label: 'Método', title: 'SQL + features', text: 'Joins, variáveis de atraso, nota de review, cortes por seller e categoria, além de framing de KPI.' },
          { label: 'Valor decisório', title: 'Experiência', text: 'Mostra onde o atrito logístico afeta a satisfação do cliente.' },
        ],
        metaLine: 'SQL · Logística · Customer Experience · Operational Analytics',
        actions: [
          { label: 'Abrir painel', href: '/dashboards/olist-delivery-experience-analytics/' },
          { label: 'Abrir repositório', href: 'https://github.com/luandarod/olist-delivery-experience-analytics', external: true },
        ],
      },
      {
        number: '09',
        metric: '22.393 filmes',
        title: 'CineGraph Network Intelligence',
        summary: 'Este projeto mostra como estrutura de grafo e sinais de texto podem transformar dados de entretenimento em lógica de recomendação, caminhos de descoberta e leitura de clusters. Conectei filmes, séries, relações de elenco e linguagem de reviews em uma única rede analítica, depois usei NetworkX e técnicas de NLP para expor padrões de colaboração, proximidade temática e novas formas de interpretar recomendação além do matching simples por metadados.',
        cluster: 'models',
        meta: [
          { label: 'Escopo', title: 'Dados em grafo', text: '22.393 filmes, 15.562 séries, 58.393 pessoas e registros de reviews.' },
          { label: 'Método', title: 'NetworkX + NLP', text: 'Modelagem de grafo, links de colaboração, TF-IDF e interpretação de sinais de texto.' },
          { label: 'Valor decisório', title: 'Recomendação', text: 'Apoia descoberta, clusterização e lógica de recomendação.' },
        ],
        metaLine: 'NetworkX · NLP · Graphs · Recommender Systems',
        actions: [
          { label: 'Abrir painel', href: 'https://cinegraph-network-intelligence-lcsr.streamlit.app/', external: true },
          { label: 'Abrir repositório', href: 'https://github.com/luandarod/cinegraph-network-intelligence', external: true },
        ],
      },
    ],
    notebookReports: [
      {
        theme: 'Farmacovigilância bayesiana',
        title: 'GLP-1 Bayesian Pharmacovigilance',
        result: 'Com openFDA/FAERS, o report compara Semaglutide e Tirzepatide por um modelo Beta-Binomial. O foco não é causalidade clínica, e sim um sinal estatístico cuidadoso sobre serious reports e viés de notificação.',
        methods: ['openFDA/FAERS', 'Beta-Binomial', 'Intervalos posteriores'],
        href: 'https://github.com/luandarod/projectsforjupyternotebook/tree/main/notebooks/glp1-bayesian-farmacovigilancia',
        linkLabel: 'Abrir report',
      },
      {
        theme: 'Inferência causal',
        title: 'Remote Work Salary Premium',
        result: 'O gap bruto de salário remoto cai depois dos ajustes: AIPW estima prêmio médio de 2,4%, com intervalo de -8,2% a 14,2%. A leitura principal é sobre seleção, confundimento e incerteza.',
        methods: ['AIPW', 'DML', 'Propensity score'],
        href: 'https://github.com/luandarod/projectsforjupyternotebook/tree/main/notebooks/remote-work-salary-causal-inference',
        linkLabel: 'Abrir report',
      },
      {
        theme: 'Séries financeiras',
        title: 'Crypto Market Regime Detection',
        result: 'Com dados recentes de BTC/ETH da Binance, o notebook separa regimes de mercado com mistura gaussiana, escolha por BIC e teste fora da amostra. O report lê volatilidade, drawdown e estabilidade dos regimes.',
        methods: ['Binance API', 'GMM', 'BIC + holdout'],
        href: 'https://github.com/luandarod/projectsforjupyternotebook/tree/main/notebooks/crypto-market-regime-detection',
        linkLabel: 'Abrir report',
      },
      {
        theme: 'Macroeconomia aplicada',
        title: 'Brazil Inflation & Monetary Regimes',
        result: 'Com séries BCB/SGS de 2002 a 2026, o projeto encontra 4 regimes por BIC e lê inflação, Selic, câmbio e juros reais junto com bibliografia sobre pass-through e inflation targeting.',
        methods: ['BCB/SGS', 'GMM', 'Revisão bibliográfica'],
        href: 'https://github.com/luandarod/projectsforjupyternotebook/tree/main/notebooks/brazil-inflation-monetary-regimes',
        linkLabel: 'Abrir report',
      },
    ],
    contact: {
      eyebrow: 'Contato',
      title: 'Vamos conectar dados, operações e ',
      accent: 'decisões.',
      note: 'Envie uma mensagem estruturada por aqui. O formulário encaminha direto para minha caixa de entrada.',
      social: [
        { label: 'GitHub', href: 'https://github.com/luandarod', external: true },
        { label: 'LinkedIn', href: 'https://www.linkedin.com/in/luanda-rodrigues', external: true },
      ],
      form: {
        labels: {
          name: 'Nome',
          company: 'Empresa',
          email: 'Email',
          message: 'Mensagem',
        },
        placeholders: {
          name: 'Seu nome',
          company: 'Empresa ou organização',
          email: 'voce@email.com',
          message: 'O que você gostaria de conversar?',
        },
        button: 'Enviar mensagem',
        sending: 'Enviando...',
        sent: 'Enviado',
        fallback: 'Tentar por email',
      },
    },
  },
};
