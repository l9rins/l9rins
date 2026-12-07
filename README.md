<div align="center">
  <img src="./assets/hero.svg" width="100%" alt="Mark Lorenz Barangan. Application security and full-stack development. I build it, then I try to break it."/>
</div>

<p align="center">
  <a href="https://www.linkedin.com/in/l9rinsishere/"><img src="https://img.shields.io/badge/LinkedIn-0B0F17?style=for-the-badge&logo=linkedin&logoColor=2DD4BF" alt="LinkedIn"/></a>
  <a href="https://l9rins-portfolio.vercel.app/"><img src="https://img.shields.io/badge/Portfolio-0B0F17?style=for-the-badge&logo=vercel&logoColor=2DD4BF" alt="Portfolio"/></a>
  <a href="mailto:marklorenzbarangan@gmail.com"><img src="https://img.shields.io/badge/Email-0B0F17?style=for-the-badge&logo=gmail&logoColor=2DD4BF" alt="Email"/></a>
  <a href="https://tryhackme.com/p/lorenzbarangan112"><img src="https://img.shields.io/badge/TryHackMe-0B0F17?style=for-the-badge&logo=tryhackme&logoColor=2DD4BF" alt="TryHackMe"/></a>
</p>

### About

Final-year BS IT student at Cebu Institute of Technology University (graduating May 2027). I build full-stack products for real clients, then test them the way an attacker would. I'm aiming that at **application and cloud security**, backed by production work, not only labs.

- **Now:** freelance full-stack engineer for a Brisbane client network (four organizations), and building an offline patient-records system for a dental clinic
- **Security work:** pre-launch reviews, secrets scanning, access control, prompt-injection testing
- **Next:** the ISC2 AI Security Certification pilot exam, January 2027
- **Looking for:** application security, cloud security and SOC internships, in Cebu or remote

### Case file

<img src="./assets/case-file.svg" width="100%" alt="Case file: a secrets scan reported no leaks but had silently stopped at commit 16. A full re-scan found a hard-coded API key, which was rotated."/>

A secrets scan of a client's production repository reported no leaks. It had silently stopped after 16 commits, because `git log` crashed partway through the history. Re-scanning every stored Git object turned up a hard-coded API key in old server code. The key was rotated, and the rate limit and production dependencies were verified before launch.

### Selected work

<table>
<tr>
<td width="50%" valign="top">

<img src="./assets/card-securcoach.svg" width="100%" alt="SecurCoach AI red-team results"/>

**[SecurCoach AI](https://github.com/l9rins/SecurCoachAI)** · An AI cybersecurity coach (Llama 3.3 70B with RAG) whose agent can call only one read-only tool. I red-teamed my own prompt-injection filter: 21 of 22 known attacks caught, but only 4 of 20 unseen ones. So the filter is a tripwire, and tool scoping is the real control.

`Python` `React` `Streamlit` `Supabase` `RAG`

</td>
<td width="50%" valign="top">

<img src="./assets/card-launchup.svg" width="100%" alt="LaunchUp access-control fix"/>

**[LaunchUp Enhanced](https://github.com/l9rins/launchup)** · Capstone, 5-person team. An unauthenticated endpoint exposed the system's internal map. I added server-side JWT and Manager-role guards, and a 404 for everyone else. I also built Gemini Vision OCR intake, tier-weighted readiness scoring and anti-hallucination guardrails.

`SvelteKit` `NestJS` `PostgreSQL` `pgvector` `Gemini`

</td>
</tr>
<tr>
<td width="50%" valign="top">

<img src="./assets/card-kapwafi.svg" width="100%" alt="KapwaFi group lending diagram"/>

**[KapwaFi](https://github.com/l9rins/KapwaFi)** · Solo build and Demo Day finalist at the APAC Stellar Hackathon. A Soroban contract in Rust with `require_auth` on every state change, anti-abuse checks and 8 unit tests. It runs on Stellar testnet with a mock USDC token.

`Rust` `Soroban` `TypeScript` `Stellar`

</td>
<td width="50%" valign="top">

<img src="./assets/card-clinic.svg" width="100%" alt="Clinic records system: data stays on the clinic machine"/>

**Clinic Records** · *Private client work.* Moving a paper-only dental clinic onto its first digital records system, now in pilot use with real patients. Local-only by design for the Data Privacy Act (RA 10173), with an Argon2id-hashed PIN, an audit log and input validation.

`TypeScript` `Offline-first` `Privacy by design`

</td>
</tr>
<tr>
<td width="50%" valign="top">

<img src="./assets/card-client.svg" width="100%" alt="Client platforms: four sites, Lighthouse 98"/>

**Client Platforms** · *Private client work.* Freelancing since 2025 for one Brisbane client across four organizations: a custom investing-education platform on AWS (98/100 Lighthouse), a 40+ page redesign, and two site launches. I hardened IAM, security groups and headers, and the client doubled the agreed fee.

`Node.js` `Express` `AWS` `Helmet`

</td>
<td width="50%" valign="top">

<img src="./assets/card-sutoydb.svg" width="100%" alt="SutoyDB clients connecting to a Redis-compatible server"/>

**[SutoyDB](https://github.com/l9rins/SutoyDB)** · A thread-safe, Redis-compatible key-value store built from scratch in Java 21: the RESP2 protocol, virtual threads, append-only-file persistence and TTL expiry, with zero dependencies.

`Java 21` `Networking` `Concurrency`

</td>
</tr>
</table>

### Stack

<img src="./assets/stack.svg" width="100%" alt="Stack. Secure: OWASP Top 10, access control, CSP and HSTS, secrets scanning, prompt-injection tests, Argon2id. Build: TypeScript, Node.js, NestJS, SvelteKit, React, Python, Java, Rust. Ship: AWS, Docker, nginx, PostgreSQL, Linux, Git."/>

### Learning in public

Events I've written up on LinkedIn:

- **AWS Community Day Cebu 2026:** security, infrastructure and AI tracks
- **Cloud Security Alliance AI Security Summit 2026:** model supply chains, agent memory, AI-assisted attackers
- **DEVCON Cebu CyberSeries:** network security fundamentals and a hands-on routing workshop
- **Microsoft Agent-a-thon (Architect track):** multi-agent orchestration and governance

<img src="./assets/footer.svg" width="100%" alt="Build it. Break it. Fix it."/>
