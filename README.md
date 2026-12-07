### About

> **Build it. Break it. Fix it.**

I'm Mark, a final-year BS IT student at Cebu Institute of Technology – University, graduating May 2027. I build software for paying clients, then test it the way an attacker would and fix what I find before it ships. I'm aiming that at **application and cloud security**, backed by production work, not only labs.

- **Building:** freelance full-stack engineer for a Brisbane client network of four organizations since 2025, plus Abella Clinic Records, a dental clinic's first digital records system, now in pilot
- **Breaking:** pre-launch security reviews, secrets scanning, access-control fixes and prompt-injection testing on client and personal projects
- **Next:** the ISC2 AI Security Certification pilot exam, January 2027
- **Looking for:** application security, cloud security and SOC internships, in Cebu or remote

### Selected work

<table>
<tr>
<td width="50%" valign="top">

### [SecurCoach AI](https://github.com/l9rins/SecurCoachAI)

<a href="https://github.com/l9rins/SecurCoachAI"><img src="https://img.shields.io/github/license/l9rins/SecurCoachAI?style=flat-square&label=License" alt="License"/></a> <a href="https://github.com/l9rins/SecurCoachAI/commits"><img src="https://img.shields.io/github/last-commit/l9rins/SecurCoachAI?style=flat-square&label=Last%20commit" alt="Last commit"/></a> <a href="https://github.com/l9rins/SecurCoachAI"><img src="https://img.shields.io/github/languages/top/l9rins/SecurCoachAI?style=flat-square" alt="Top language"/></a>

<img src="./assets/card-securcoach.svg" width="100%" alt="SecurCoach AI red-team results"/>

An AI cybersecurity coach (Llama 3.3 70B with RAG) whose agent can call only one read-only tool. I red-teamed my own prompt-injection filter: 21 of 22 known attacks caught, but only 4 of 20 unseen ones. So the filter is a tripwire, and tool scoping is the real control.

`Python` `React` `Streamlit` `Supabase` `RAG`

</td>
<td width="50%" valign="top">

### [LaunchUp Enhanced](https://github.com/l9rins/launchup)

<a href="https://github.com/l9rins/launchup"><img src="https://img.shields.io/github/license/l9rins/launchup?style=flat-square&label=License" alt="License"/></a> <a href="https://github.com/l9rins/launchup/commits"><img src="https://img.shields.io/github/last-commit/l9rins/launchup?style=flat-square&label=Last%20commit" alt="Last commit"/></a> <a href="https://github.com/l9rins/launchup"><img src="https://img.shields.io/github/languages/top/l9rins/launchup?style=flat-square" alt="Top language"/></a>

<img src="./assets/card-launchup.svg" width="100%" alt="LaunchUp access-control fix"/>

Capstone, 5-person team. An unauthenticated endpoint exposed the system's internal map. I added server-side JWT and Manager-role guards, and a 404 for everyone else. I also built Gemini Vision OCR intake, tier-weighted readiness scoring and anti-hallucination guardrails.

`SvelteKit` `NestJS` `PostgreSQL` `pgvector` `Gemini`

</td>
</tr>
<tr>
<td width="50%" valign="top">

### [KapwaFi](https://github.com/l9rins/KapwaFi)

<a href="https://github.com/l9rins/KapwaFi"><img src="https://img.shields.io/github/license/l9rins/KapwaFi?style=flat-square&label=License" alt="License"/></a> <a href="https://github.com/l9rins/KapwaFi/commits"><img src="https://img.shields.io/github/last-commit/l9rins/KapwaFi?style=flat-square&label=Last%20commit" alt="Last commit"/></a> <a href="https://github.com/l9rins/KapwaFi"><img src="https://img.shields.io/github/languages/top/l9rins/KapwaFi?style=flat-square" alt="Top language"/></a>

<img src="./assets/card-kapwafi.svg" width="100%" alt="KapwaFi group lending diagram"/>

Solo build and Demo Day finalist at the APAC Stellar Hackathon. A Soroban contract in Rust with `require_auth` on every state change, anti-abuse checks and 8 unit tests. It runs on Stellar testnet with a mock USDC token.

`Rust` `Soroban` `TypeScript` `Stellar`

</td>
<td width="50%" valign="top">

### Abella Clinic Records

<img src="https://img.shields.io/badge/Code-private%20client%20work-555?style=flat-square" alt="Private client work"/> <img src="https://img.shields.io/badge/Status-in%20pilot-2ea44f?style=flat-square" alt="Status"/>

<img src="./assets/card-clinic.svg" width="100%" alt="Clinic records system: data stays on the clinic machine"/>

Moving a paper-only dental clinic onto its first digital records system, now in pilot use with real patients. Local-only by design for the Data Privacy Act (RA 10173), with an Argon2id-hashed PIN, an audit log and input validation.

`TypeScript` `Offline-first` `Privacy by design`

</td>
</tr>
<tr>
<td width="50%" valign="top">

### Client Platforms

<img src="https://img.shields.io/badge/Code-private%20client%20work-555?style=flat-square" alt="Private client work"/> <img src="https://img.shields.io/badge/Status-live-2ea44f?style=flat-square" alt="Status"/>

<img src="./assets/card-client.svg" width="100%" alt="Client platforms: four sites, Lighthouse 98"/>

Freelancing since 2025 for one Brisbane client across four organizations: a custom investing-education platform on AWS (98/100 Lighthouse), a 40+ page redesign, and two site launches. I hardened IAM, security groups and headers, and the client doubled the agreed fee.

`Node.js` `Express` `AWS` `Helmet`

</td>
<td width="50%" valign="top">

### [SutoyDB](https://github.com/l9rins/SutoyDB)

<a href="https://github.com/l9rins/SutoyDB"><img src="https://img.shields.io/github/license/l9rins/SutoyDB?style=flat-square&label=License" alt="License"/></a> <a href="https://github.com/l9rins/SutoyDB/commits"><img src="https://img.shields.io/github/last-commit/l9rins/SutoyDB?style=flat-square&label=Last%20commit" alt="Last commit"/></a> <a href="https://github.com/l9rins/SutoyDB"><img src="https://img.shields.io/github/languages/top/l9rins/SutoyDB?style=flat-square" alt="Top language"/></a>

<img src="./assets/card-sutoydb.svg" width="100%" alt="SutoyDB clients connecting to a Redis-compatible server"/>

A thread-safe, Redis-compatible key-value store built from scratch in Java 21: the RESP2 protocol, virtual threads, append-only-file persistence and TTL expiry, with zero dependencies.

`Java 21` `Networking` `Concurrency`

</td>
</tr>
</table>
