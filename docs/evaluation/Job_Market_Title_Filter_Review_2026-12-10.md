# Job Market Title Filter Review (2026-12-10)

Status: drafted by the author (an AI session) from posting titles only. This is the author's filter, not an independent review. The owner accepted every judgement call as listed on 2026-12-10.

Indeed's searches, especially the "junior" and "graduate" ones, return many unrelated jobs (mechanical, HVAC, quality, BIM, AutoCAD and data-centre facility roles). Title filter `t1` (`backend/services/job_market_title_filter.py`) decides which postings count towards seniority totals and skill demand. Raw postings stay unchanged in `data/raw/indeed/`; the loader applies the filter and stores the dictionary version as `<version>+t1`.

## Rules In Plain Words

A posting counts when its title matches at least one keep rule and no drop rule (case-insensitive).

**Software Engineer**

- Keep: "software" followed by engineer, developer or programmer; any developer or programmer title; full-stack; backend or frontend engineer; DevOps and site reliability; platform engineer; mobile, iOS or Android engineer or developer; a language (Python, Java, .NET, C++, C#, React) followed by engineer or developer; forward deployed engineer.
- Drop: data engineer, scientist or analyst titles (other careers); machine learning engineer; mechanical, electrical, civil, HVAC, process, project, quality and validation; field application, deskside, desktop and helpdesk; IT or technical support; technician and draftsman; BIM, AutoCAD and construction; sales; analyst (except "analyst programmer").

**Data Engineer**

- Keep: "data" followed by engineer; data engineering; data platform, infrastructure or warehouse; ETL, big data and analytics engineer; Databricks; data integration.
- Drop: data centre or data center roles of any kind; analyst titles (unless the title also says data engineer); data science; machine learning engineer; coordinator and data entry; customer engineer; cloud platform engineer; forward deployed roles.

Titles are listed below without company names, URLs or descriptions. Bold notes mark judgement calls.

## Software Engineer (run file `software_engineer_2026-12-04T090830Z`)

| | Entry | Mid | Unknown | Non-senior | Senior | Total |
| --- | --- | --- | --- | --- | --- | --- |
| Raw | 80 | 32 | 62 | 174 | 53 | 227 |
| Kept | 36 | 30 | 58 | 124 | 50 | 174 |

| Title | Postings (levels) | Result | Judgement call |
| --- | --- | --- | --- |
| #EG Junior Data Engineer (Databricks) | 1 entry | dropped |  |
| (SG) Software Developer | 1 entry | kept |  |
| 24. Software Engineer (Junior) - KT | 1 entry | kept |  |
| [T04] Cloud Engineer (Open to fresher) - Permanent Role | 1 entry | dropped | **Dropped: belongs to the Cloud/Platform Engineer career.** |
| [T07] DevOps Engineer (PERM) - Open to Fresh Graduates | 1 entry | kept | **Kept: DevOps is in the keep list.** |
| AI Application Engineer | 1 mid | dropped | **Dropped: AI/ML Engineer career.** |
| AI Data Engineer (Nucleus Graduate Programme) | 1 entry | dropped |  |
| AI Developer | 1 unknown | kept | **Kept: a developer title.** |
| AI Full-Stack Engineer | 1 mid | kept |  |
| AI Quality Assurance Intern | 1 entry | dropped |  |
| AI Software Engineer | 1 entry | kept |  |
| AI Software Engineer (Nucleus Graduate Programme) | 2 entry | kept |  |
| AI Software Engineer*** | 1 senior | kept |  |
| AI/Machine Learning Engineer (Junior/Senior) | 1 senior | dropped |  |
| Analyst Programmer | 1 entry | kept | **Kept: a programmer title (the analyst exclusion skips "analyst programmer").** |
| Assistant Engineer | 1 entry | dropped |  |
| ASSISTANT ENGINEER | 2 entry | dropped |  |
| Assistant Engineer (M&E HVAC, Cleanroom/Semiconductor) | 1 entry | dropped |  |
| Associate - EY-Parthenon, Software Strategy (2027 Graduates) | 1 unknown | dropped | **Dropped: consulting role.** |
| Associate, Full-Stack Engineering | 1 entry | kept |  |
| Audio Software Engineer | 1 unknown | kept | **Kept: software title.** |
| Backend Engineer | 1 mid, 1 unknown | kept |  |
| Backend Engineer – Government / AI / GenAI (Python) (1-2 Years Experience) (1 Year Contract) | 1 mid | kept |  |
| BIM modeller | 1 unknown | dropped |  |
| Cloud Engineer (Entry-Level / Open to Fresh Graduates) | 1 entry | dropped | **Dropped: belongs to the Cloud/Platform Engineer career.** |
| Customer Engineer | 1 unknown | dropped |  |
| Day 2 Software Engineer | 1 senior | kept |  |
| Desktop Support Engineer (Contract) | 1 unknown | dropped |  |
| Developer | 1 mid, 2 unknown, 1 senior | kept |  |
| Digital Engineer (Construction) | 1 entry | dropped |  |
| Embedded Software Engineer | 1 mid | kept | **Kept: software title, hardware-adjacent.** |
| Engineer – VMware Cloud Foundation (VCF) 9.x | 1 senior | dropped | **Dropped: cloud infrastructure, Cloud/Platform Engineer career.** |
| Engineer, Engineering Digital Solutions (Management Trainee) | 1 entry | dropped |  |
| Engineer, Engineering Transformation (Management Trainee) | 1 entry | dropped |  |
| Expert Frontend Engineer (React.JS & React Native) | 1 senior | kept |  |
| Forward Deployed AI Engineer (Junior) | 1 entry | kept | **Kept: customer-facing software engineering.** |
| Forward Deployed Engineer (Associate) | 1 senior | kept | **Kept: customer-facing software engineering.** |
| Forward Deployed Software Engineer - Platforms Engineering | 1 mid | kept | **Kept: customer-facing software engineering.** |
| Freelance Software Developer (Ad Hoc Contract) | 1 unknown | kept |  |
| Frontend / Full Stack Engineer | 1 mid | kept |  |
| Frontend Developer | 1 mid | kept |  |
| Frontend Developer (ReactJS) | 1 unknown | kept |  |
| Frontend Engineer (React MFE – Card & Unsecured Loan) | 1 senior | kept |  |
| Frontend Engineer - G&A Solutions Engineering | 1 senior | kept |  |
| Full Stack AI Engineer (US top Adtech company & Fully remote) | 1 senior | kept |  |
| Full Stack AI Engineer - #1789 | 1 unknown | kept |  |
| Full Stack Developer | 2 unknown, 1 senior | kept |  |
| Full Stack Developer (AI-Enabled) | 1 senior | kept |  |
| Full Stack Engineer | 4 unknown, 2 senior | kept |  |
| Full Stack Engineer (AI Developer) - #1773 | 1 mid | kept | **Kept: a developer title.** |
| Full Stack Engineer (AI) | 1 mid, 1 senior | kept |  |
| Full Stack Engineer (AI) - #1766 | 1 unknown | kept |  |
| Full Stack Engineer (Front end) | 1 unknown | kept |  |
| Full Stack Engineer (React / Python / AI-Enabled Apps) \| Contract | 1 unknown | kept |  |
| Full Stack Engineer - #1846 | 1 senior | kept |  |
| Full Stack Engineer [ 5 days, Havelock/Chinatown ] | 1 unknown | kept |  |
| Full Stack Engineer – Turn Promising AI Prototypes into Real Solutions for Government \| Contract | 1 unknown | kept |  |
| Full Stack Software Engineer | 2 unknown | kept |  |
| Full Stack Software Engineer (Multiple vacancies, Islandwide locations) | 1 senior | kept |  |
| Full Stack/ Software Engineer (Web Applications) | 1 senior | kept |  |
| Full-Stack Engineer - #1849 | 1 unknown | kept |  |
| Full-Stack Software Developer | 1 unknown | kept |  |
| Full-Stack software Engineer (Node.js, React & LLM Applications) \| Contract | 1 mid | kept |  |
| Full-Stack Software Engineer, Reinforcement Learning | 1 mid | kept |  |
| Fullstack Engineer (AI Platform) | 1 unknown | kept |  |
| GenAI Engineer | 1 entry | dropped | **Dropped: AI/ML Engineer career; AI titles that also say software, full-stack or developer are kept.** |
| Instrumentation and Control Engineer | 1 entry | dropped |  |
| Intern, IT Deskside Engineer | 1 entry | dropped |  |
| IT & Digital Signage Support Technician / Engineer (5-Day Week / Hands-On) | 1 entry | dropped |  |
| IT Infrastructure Engineer | 1 entry | dropped |  |
| IT Infrastructure Engineer (Fresh Graduates Welcome) | 1 entry | dropped |  |
| IT Programmer (Junior) | 1 entry | kept |  |
| IT Software Developer and Support | 1 unknown | kept | **Kept: a developer role with support duties.** |
| IT Support Engineer (EUC Level 1) | 1 entry | dropped |  |
| IT Support Engineer (Level 1) | 1 entry | dropped |  |
| Java (Software Developer) | 1 mid | kept |  |
| Java developer | 1 mid | kept |  |
| Java Developer | 1 unknown | kept |  |
| Java Fullstack Engineer - #1791 | 1 mid | kept |  |
| Java Software Engineers \| Global Investment Institution \| Singapore | 1 unknown | kept |  |
| Junior .NET Developer | 1 entry | kept |  |
| Junior / Senior Control Systems Research Engineer | 1 senior | dropped |  |
| Junior Agile Business Analyst | 1 entry | dropped |  |
| Junior Application Support Analyst | 1 entry | dropped |  |
| Junior autocad draftman | 1 entry | dropped |  |
| Junior Data Engineer | 1 entry | dropped |  |
| Junior Data Engineer - #1400 | 1 entry | dropped |  |
| Junior Data Engineer [20261042355] | 1 entry | dropped |  |
| Junior Data Scientist - AX26008 | 1 entry | dropped |  |
| Junior Design Engineer | 1 entry | dropped |  |
| Junior Digital Construction Product Consultant | 1 entry | dropped |  |
| Junior Field Application Engineer - Singapore | 1 entry | dropped |  |
| Junior Full-Stack Developer | 1 entry | kept |  |
| Junior Java Developer | 1 entry | kept |  |
| Junior Lighting & Electrical Technician | 1 entry | dropped |  |
| Junior Mechanical Engineer | 1 entry | dropped |  |
| Junior Mechanical Engineer – Semiconductor Equipment | 1 entry | dropped |  |
| Junior Network Engineer | 1 entry | dropped |  |
| Junior Nutanix Infrastructure Engineer | 1 entry | dropped |  |
| Junior Quality Assurance Engineer [20261042355] | 1 entry | dropped |  |
| Junior Software Application Engineer [20261042355] | 1 entry | kept |  |
| Junior Software Engineer | 1 entry, 1 senior | kept |  |
| Junior Software Engineer (C++ Middleware & Interfaces) | 3 entry | kept |  |
| Junior Software Engineer [20261042355] | 1 entry | kept |  |
| Junior Software Engineer – C++ Middleware & Interfaces | 1 entry | kept |  |
| Junior software engineer(C++ Middleware & Interfaces) | 1 entry | kept |  |
| Junior/Senior DevOps Engineer \| Permanent | 1 senior | kept | **Kept: DevOps is in the keep list.** |
| Junior/Senior Software Engineers | 1 senior | kept |  |
| Maintenance Engineer (Junior Position) - Training Simulator Systems | 1 entry | dropped |  |
| MES Engineer (Pharma) | 1 entry | dropped |  |
| Mobile Developer | 1 senior | kept |  |
| Network Technical Support Engineer L1.5 Service Assurance | 1 entry | dropped |  |
| Process Engineer | 1 entry | dropped |  |
| Project Engineer | 1 entry | dropped |  |
| Python Developer | 1 mid | kept |  |
| Python Engineer, Crypto - Singapore- Global Quant Firm | 1 entry | kept |  |
| R&D Engineering Graduate (System Verification) | 1 entry | dropped |  |
| React UI Developer | 1 unknown | kept |  |
| Senior Backend Developer | 1 senior | kept |  |
| Senior Developer - JavaScript, React.js, Java | 1 senior | kept |  |
| Senior Software Engineer | 4 senior | kept |  |
| Senior/Software Engineer | 1 senior | kept |  |
| Singapore Woodlands Semicon Surface Treatment & Precision Cleaning Company - Entry-Level Mechanical / QA / Production Engineer 新加坡兀蘭(Woodlands)半導體表面處理與精密清洗企業 - 初階機械 / 品保 / 生產工程師(歡迎應屆畢業生 / 接受無經驗) | 1 entry | dropped |  |
| Site Reliability Engineer, AI Platform (2027 Graduate) | 1 entry | kept | **Kept: site reliability is in the keep list.** |
| Software & DevOps Engineer (Fresh Graduate Welcome) | 1 entry | kept | **Kept: DevOps is in the keep list.** |
| Software Application Engineer (Changi Airport) | 1 unknown | kept |  |
| Software Developer | 1 entry, 2 mid, 3 unknown, 4 senior | kept |  |
| SOFTWARE DEVELOPER | 2 unknown | kept |  |
| Software Developer (.NET) | 1 mid | kept |  |
| Software Developer (2-Years Contract) | 1 mid | kept |  |
| Software Developer (C# / .NET) - Banking | 1 mid | kept |  |
| Software Developer (Java) - Contract | 1 unknown | kept |  |
| Software Developer - FileNet | 1 unknown | kept |  |
| Software Developer \| Node.js & JavaScript | 1 senior | kept |  |
| Software Developers (Jurong East) | 1 unknown | kept |  |
| Software Developers [MANY OPENINGS] | 1 unknown | kept |  |
| Software Engineer | 5 entry, 1 mid, 8 unknown, 3 senior | kept |  |
| SOFTWARE ENGINEER | 1 unknown, 2 senior | kept |  |
| Software engineer | 1 unknown | kept |  |
| Software Engineer ( Contract ) \| Able to start work immediate | 1 mid | kept |  |
| Software Engineer (AI Engineer) - #1840 | 1 mid | kept |  |
| Software Engineer (C++ / Java / JavaScript) | 1 unknown | kept |  |
| Software Engineer (Frontend Development) - #1799 | 1 senior | kept |  |
| Software Engineer (Java / Python) – Banking | 1 mid | kept |  |
| Software Engineer (Junior) | 1 entry | kept |  |
| Software Engineer (Machine Control) | 1 senior | kept | **Kept: software title, hardware-adjacent.** |
| Software Engineer (Manufacturing System) | 1 unknown | kept |  |
| Software Engineer (Min 1 year of experience) | 1 unknown | kept |  |
| Software Engineer (Multiple Openings) – Java / JavaScript / C++ | 1 unknown | kept |  |
| Software Engineer (Permanent) | 1 mid | kept |  |
| Software Engineer (Python / Backend) | 1 unknown | kept |  |
| Software Engineer (Senior) | 1 senior | kept |  |
| Software Engineer - A26473 | 1 unknown | kept |  |
| Software Engineer - Backend | 1 senior | kept |  |
| Software Engineer - Java Python | 1 senior | kept |  |
| Software Engineer /Assistant | 1 senior | kept |  |
| Software Engineer 2 | 1 mid, 1 unknown | kept |  |
| Software Engineer Intern | 2 entry | kept |  |
| Software Engineer Intern (Realtime Equipment Communication and Factory Automation Solution) | 1 entry | kept |  |
| Software Engineer Intern - Backend | 1 entry | kept |  |
| Software Engineer Intern / Fresh Graduate | 1 entry | kept |  |
| Software Engineer \| Work from Office \| CONTRACT | 1 senior | kept |  |
| Software Engineer, AICET - NUS (1-year Contract; Renewable) | 1 unknown | kept |  |
| Software Engineer, Digital Platform | 1 mid | kept |  |
| Software Engineer/ Full Stack Engineer | 1 senior | kept |  |
| Software Engineers [MANY OPENINGS] | 1 unknown | kept |  |
| Software Implementation Engineer | 1 mid | kept | **Kept: software title, though it may be deployment-heavy.** |
| Software Programmer | 1 unknown | kept |  |
| Software Senior Engineer | 1 senior | kept |  |
| Software Test Engineer | 1 mid | kept | **Kept: software testing is software engineering work.** |
| Staff Software Engineer | 3 senior | kept |  |
| System Integration Engineer | 1 entry | dropped | **Dropped: systems integration, not clearly software development.** |
| Technical Lead(Frontend Developer .NET) | 1 senior | kept |  |
| Vision Engineer (C# / Microsoft Visual Studio) | 1 mid | dropped | **Dropped: machine-vision role; the language appears only in brackets.** |

## Data Engineer (run file `data_engineer_2026-12-10T060352Z`)

| | Entry | Mid | Unknown | Non-senior | Senior | Total |
| --- | --- | --- | --- | --- | --- | --- |
| Raw | 65 | 29 | 41 | 135 | 82 | 217 |
| Kept | 11 | 15 | 22 | 48 | 55 | 103 |

| Title | Postings (levels) | Result | Judgement call |
| --- | --- | --- | --- |
| #EG Junior Data Engineer (Databricks) | 2 entry | kept |  |
| (SG) Data Engineer | 1 mid | kept |  |
| 21. Data Engineer (Senior) - KT | 1 senior | kept |  |
| 22. Data Engineer (Junior) - KT | 1 entry | kept |  |
| 24. Software Engineer (Junior) - KT | 1 entry | dropped |  |
| [T04] Junior/Senior Data Engineer - Permanent Role | 1 senior | kept |  |
| Agentic Data Cloud Customer Engineer, Google Cloud | 1 senior | dropped | **Dropped: pre-sales / customer role.** |
| AI Engineer (Generative AI & LLM Agents) New Headcount | 1 entry | dropped |  |
| AI Engineer (Graduate) | 1 entry | dropped |  |
| AI Engineer (Intern) | 1 entry | dropped |  |
| AI Engineer (Synthetic Data) | 1 unknown | dropped | **Dropped: AI or research role.** |
| AI Full Stack & Data Integration Engineer | 1 senior | kept | **Kept: data integration role, mixed with full stack.** |
| Algorithm Engineer — Robotics Data | 1 unknown | dropped | **Dropped: algorithm / research role.** |
| Analyst, Rates | 1 senior | dropped |  |
| Analytics Engineer | 1 mid | kept |  |
| Application Engineer, Data Centre, Southeast Asia | 1 senior | dropped |  |
| ASSISTANT ENGINEER | 1 entry | dropped |  |
| Assistant Engineer | 1 entry | dropped |  |
| Assistant QA/QC Engineer | 1 entry | dropped |  |
| Assistant Validation Engineer | 1 entry | dropped |  |
| Assitant Engineer (Project) /Fresh grad @Chai Chee | 1 entry | dropped |  |
| Associate - EY-Parthenon, Software Strategy (2027 Graduates) | 1 unknown | dropped |  |
| Associate Data Engineer | 1 unknown | kept |  |
| AWS Data Engineer | 2 senior | kept |  |
| Backend Engineer | 1 unknown | dropped |  |
| Backend Engineer (Data Platform) | 1 unknown | kept | **Kept: data platform role.** |
| Backend Engineer Intern, Data Infrastructure - Big Data Platform (Spring 2027) | 1 entry | kept | **Kept: data infrastructure role (intern).** |
| Big Data Engineer, Web3 | 1 senior | kept |  |
| BIM Designer (Fresh Graduates welcome!) | 1 entry | dropped |  |
| BIM Modeler / Junior Architectural Coordinator | 1 entry | dropped |  |
| Business Analyst - Applications & Cloud Delivery | 1 entry | dropped |  |
| Cell Culture Engineer | 1 entry | dropped |  |
| Chemistry Analysis Laboratory Engineer | 1 entry | dropped |  |
| Cloud Platform Engineer (Azure, AI & Data Platforms) | 1 senior | dropped | **Dropped: belongs to the Cloud/Platform Engineer career.** |
| Computer Vision Engineer | 1 mid | dropped |  |
| Customer Engineer | 1 unknown | dropped | **Dropped: pre-sales / customer role.** |
| Data & AI Platform Engineer | 1 entry | kept | **Kept: data platform role.** |
| Data AI Engineer | 1 senior | kept | **Kept: data engineering with AI work.** |
| Data Analysis Engineer | 1 unknown | kept | **Kept: an engineer title naming data; borderline with analyst roles.** |
| Data Analyst (Central, Banking) | 1 mid | dropped |  |
| Data Analyst (Data Transformation) | 1 mid | dropped |  |
| Data Analyst (Internal Audit) | 1 mid | dropped |  |
| Data Analyst*** | 1 senior | dropped |  |
| Data and AI Engineer (6 months contract, renewable) | 1 senior | kept | **Kept: data engineering with AI work.** |
| Data Architect / Senior Data Engineer | 1 senior | kept |  |
| Data Backend Engineer ( Build Real-Time Data Pipelines for Robotics & Smart Surveillance ) \| Contract | 1 unknown | kept |  |
| Data Center Engineer | 3 unknown, 1 senior | dropped |  |
| Data Centre Business and Transformation Analyst | 1 entry | dropped |  |
| DATA CENTRE ENGINEER- Tuas | 1 unknown | dropped |  |
| Data Centre Facilities Engineer (Manager) | 1 senior | dropped |  |
| Data Centre Infrastructure Design Engineer (Remote) | 1 unknown | dropped |  |
| Data Centre Operations Engineer | 1 entry, 1 mid | dropped |  |
| Data Centre Project Engineer | 1 mid | dropped |  |
| Data engineer | 1 unknown | kept |  |
| Data Engineer | 4 mid, 3 unknown, 14 senior | kept |  |
| Data Engineer (Advanced Process Innovation) | 1 senior | kept |  |
| Data Engineer (AIR Lab) | 1 senior | kept |  |
| Data Engineer (AMK) | 1 unknown | kept |  |
| Data Engineer (Associate/Consultant) | 1 unknown | kept |  |
| Data Engineer (Cloudera, Big Data & Analytics Platform) | 1 mid | kept |  |
| Data Engineer (Collibra Data Lineage) | 1 senior | kept |  |
| Data Engineer (E-Commerce / Marketing Analytics) | 1 unknown | kept |  |
| Data Engineer (GCP) | 1 mid | kept |  |
| Data Engineer (Junior/ Senior \| Permanent) | 1 senior | kept |  |
| Data Engineer (MOE) | 1 unknown | kept |  |
| Data Engineer (PERM) | 1 mid | kept |  |
| Data Engineer (SAS & Financial Reporting SME) | 1 unknown | kept |  |
| Data Engineer (Software) - #1841 | 1 unknown | kept |  |
| Data Engineer - #1833 | 1 mid | kept |  |
| Data Engineer - #1836 | 1 unknown | kept |  |
| Data Engineer - A26466 | 1 mid | kept |  |
| Data Engineer - Contract | 1 senior | kept |  |
| Data Engineer - Data Goverance | 1 mid | kept |  |
| Data Engineer - Databricks Platform | 1 unknown | kept |  |
| Data Engineer - Iceberg/Snowflake | 1 senior | kept |  |
| Data Engineer - Snowflake / Apache Iceberg / Python | 1 senior | kept |  |
| Data Engineer / Analyst | 1 unknown | kept | **Kept: names data engineer, so the analyst exclusion does not apply.** |
| Data Engineer / Senior Data Engineer | 1 senior | kept |  |
| Data Engineer [20261032574] | 1 mid | kept |  |
| Data Engineer Intern | 1 entry | kept |  |
| Data Engineer — AMK | 1 mid | kept |  |
| Data Engineer( Snowflake, ETL/ELT ) – Contract | 2 senior | kept |  |
| Data Engineer, Product Data Development | 1 mid | kept |  |
| Data Engineer-Reporting and Analytics Developer | 1 unknown | kept |  |
| Data Engineer/Senior | 1 senior | kept |  |
| Data Governance Platform Engineer(Digital Trust) | 1 senior | kept | **Kept: data governance is a Data Engineer dictionary skill.** |
| Data Migration Engineer | 1 unknown | kept | **Kept: data migration is data engineering work.** |
| Data Science Engineer | 1 unknown | dropped | **Dropped: Data Scientist career.** |
| Data Warehouse Architect | 1 senior | kept | **Kept: data warehousing role (senior).** |
| Databricks Data Engineer | 1 unknown | kept |  |
| DevSecOps & Data Governance Engineer\|Contract \| Resume Booster | 1 unknown | kept | **Kept: data governance engineering; mixed with DevSecOps.** |
| Digital Engineer (Construction) | 1 entry | dropped |  |
| Electrical Design Engineer (Data Centre) | 1 senior | dropped |  |
| ENGINEER, DESIGN (MECHANICAL) | 1 entry | dropped |  |
| Engineer, PDE Yield Enhancement | 1 senior | dropped |  |
| Engineer, Quality Assurance | 1 entry | dropped |  |
| Engineering Assistant | 1 entry | dropped |  |
| ETL Data Engineer | 1 senior | kept |  |
| Facilities Engineer, NOC (Data Centre) | 1 senior | dropped |  |
| Facilities Monitoring Engineer (Data Centre) | 1 mid | dropped |  |
| Facility Operation Centre Engineer (Data Centre) | 1 mid | dropped |  |
| Field Data & Operations Associate | 1 entry | dropped |  |
| Finance Assistant | 1 entry | dropped |  |
| Firmware Security Engineer – Fresh Graduate | 1 entry | dropped |  |
| Forward Deployed Engineer (Full-Time Role with Sponsored Training) | 1 senior | dropped | **Dropped: a forward-deployed role.** |
| Forward Deployment Software Engineer – Automation & Data Platforms | 1 senior | dropped | **Dropped: a forward-deployed software role.** |
| FP&A Analyst – Data Analytics & Automation | 1 mid | dropped |  |
| Full-Stack Engineer | 1 mid | dropped |  |
| GenAI Engineer | 1 entry | dropped |  |
| Graduate Automation Engineer | 1 entry | dropped |  |
| Graduate Engineer Data Coordinator (Fresh Graduates welcome!) | 1 entry | dropped | **Dropped: coordinator role.** |
| Graduate Engineer – Rail Noise and Vibration | 1 entry | dropped |  |
| Hiring for Data Engineer -AWS and databrick | 1 senior | kept |  |
| Hybrid Data Center Engineer (L2/ L3) | 1 senior | dropped |  |
| IC Design Engineer - East - WCDT | 1 entry | dropped |  |
| IT Support Engineer (EUC Level 1) | 1 entry | dropped |  |
| Junior Application Support Analyst | 1 entry | dropped |  |
| Junior Data Engineer | 2 entry | kept |  |
| Junior Data Engineer - #1400 | 1 entry | kept |  |
| Junior Data Engineer [20261042355] | 1 entry | kept |  |
| Junior Digital Construction Product Consultant | 1 entry | dropped |  |
| Junior Engineering Engineer | 1 entry | dropped |  |
| Junior Field Application Engineer - Singapore | 1 entry | dropped |  |
| Junior Implementation Engineer | 1 entry | dropped |  |
| Junior Mechanical Engineer, Cryogenics and Quantum Hardware | 1 entry | dropped |  |
| Junior Network Engineer | 1 entry | dropped |  |
| Junior Nutanix Infrastructure Engineer | 1 entry | dropped |  |
| Junior Project Engineer Assistant (Woodlands/Yishun/Pasir Ris x10) | 1 entry | dropped |  |
| Junior Quality Engineer \| Oil & Gas MNC \| 5 days | 1 entry | dropped |  |
| Junior Software Engineer | 1 entry, 1 senior | dropped |  |
| Junior Software Engineer (C++ Middleware & Interfaces) | 1 entry | dropped |  |
| Junior Software Engineer – C++ Middleware & Interfaces | 1 entry | dropped |  |
| Junior software engineer(C++ Middleware & Interfaces) | 1 entry | dropped |  |
| Junior Validation Engineer | 2 entry | dropped |  |
| JUNIOR/SENIOR DATA ENGINEER | 1 senior | kept |  |
| Junior/Senior Data Engineer | 1 senior | kept |  |
| Layout Engineer | 1 senior | dropped |  |
| Linux Server Operations Engineer (5 days / MNC data centre) | 1 mid | dropped | **Dropped: server operations at a data centre.** |
| Machine Learning Engineer (Production Systems)\| Retail & Supply Chain AI | 1 unknown | dropped |  |
| Machine Learning Engineer – Foundation Model Training | 1 unknown | dropped |  |
| Maintenance Engineer (Junior Position) - Training Simulator Systems | 1 entry | dropped |  |
| Mechanical Design Engineer (Robotic Endoscope) \| Loyang | 1 senior | dropped |  |
| Mechanical Research Engineer (all levels) | 1 unknown | dropped |  |
| MES Engineer (Pharma) | 1 entry | dropped |  |
| Process Engineer | 1 senior | dropped |  |
| Process Engineering (Diffusion Process) - GRIT Traineeship | 1 unknown | dropped |  |
| Process Engineering Trainee (Wet Process) - GRIT Traineeship | 1 entry | dropped |  |
| Process Re-engineer (Business Analyst – Data & AI) | 1 mid | dropped |  |
| Product Design Engineer | 1 senior | dropped |  |
| Project Engineer (Mechanical Engineering / Data Centre) | 1 senior | dropped |  |
| Python Automation Engineer (Data / ETL / Banking) | 1 entry | kept |  |
| QA/QC ENGINEER (ACMV/DATA CENTRE) | 1 senior | dropped |  |
| Quality Engineer (Junior) | 1 entry | dropped |  |
| R&D Engineering Graduate (System Verification) | 1 entry | dropped |  |
| R&D Process Engineer (Entry-level) | 1 entry | dropped |  |
| Research Engineer, Synthetic Data | 1 mid | dropped | **Dropped: AI or research role.** |
| Research Technical Staff (RTS) - #1859 | 1 senior | dropped |  |
| Senior AWS Data Engineer | 1 senior | kept |  |
| Senior Data analyst | 1 senior | dropped |  |
| Senior Data Engineer | 4 senior | kept |  |
| Senior Data Engineer (Databricks) | 1 senior | kept |  |
| Senior Data Engineer (Permanent) | 1 senior | kept |  |
| Senior Data Engineer - #1853 | 1 senior | kept |  |
| Senior Data Engineer – Big Data & Streaming | 1 senior | kept |  |
| Senior Data Engineer – Databricks | 1 senior | kept |  |
| Senior Data Engineer-Databricks | 1 senior | kept |  |
| Senior Databricks - Data Engineer | 1 senior | kept |  |
| Senior Engineer I, Data, BIA & AI | 1 senior | dropped | **Dropped: the title does not name a data-engineering role (senior, so no effect on non-senior totals).** |
| Senior/Staff Engineer - Web3 - Onchain Data | 1 senior | dropped | **Dropped: the title does not name a data-engineering role (senior, so no effect on non-senior totals).** |
| Senior/Staff Engineer, Data Platform Development | 1 senior | kept | **Kept: data platform role (senior).** |
| Service Engineer (Data Centre) | 1 mid | dropped |  |
| Service Engineer X2 (Mechanical Engineering \| Data Centre) | 1 senior | dropped |  |
| Singapore Woodlands Semicon Surface Treatment & Precision Cleaning Company - Entry-Level Mechanical / QA / Production Engineer 新加坡兀蘭(Woodlands)半導體表面處理與精密清洗企業 - 初階機械 / 品保 / 生產工程師(歡迎應屆畢業生 / 接受無經驗) | 1 entry | dropped |  |
| Software Engineer (Commodities Data Engineering) | 1 unknown | kept | **Kept: the title names data engineering.** |
| Software Engineer (Manufacturing System) | 1 unknown | dropped |  |
| Sr Data Engineer | 1 senior | kept |  |
| Staff Data Engineer | 1 senior | kept |  |
| Strategic Cloud Engineer, Data Analytics | 1 senior | dropped | **Dropped: cloud role.** |
| Technical Engineer (Building) 5 Days work week | 1 unknown | dropped |  |
| Technical Sales Engineer - Data Centres (APAC) | 1 unknown | dropped |  |
| Technology Analyst (Graduate) | 1 entry | dropped |  |
| Time Series Foundation Model Algorithm Engineer Graduate (Global E-Commerce, Supply Chain And Logistics) - 2027 Start (PhD) | 1 entry | dropped |  |
| Trading Engineer | 1 senior | dropped |  |
| Word Press Developer - #1830 | 1 unknown | dropped |  |
