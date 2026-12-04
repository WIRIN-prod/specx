# Security standards

## Sources

- OWASP, [Application Security Verification Standard (ASVS)](https://owasp.org/ASVS/). ASVS 5.0 has three cumulative levels, L1 to L3. The level is a user decision. Secondary sources say 5.0 has about 350 requirements; check the official list. Cite requirements with the version, for example `v5.0.0-6.2.1`.
- NIST, [Secure Software Development Framework, SP 800-218](https://csrc.nist.gov/Projects/SSDF). Practice PW.7 reviews code and PW.8 tests executable code. The task text of PW.8 was not checked in this release.
- OWASP, [LLM06:2025 Excessive Agency](https://genai.owasp.org/llmrisk/llm062025-excessive-agency/). Trim the tools, scope permissions, keep humans in the loop for high-impact actions, enforce authorization outside the model, and log activity.
- Threat modeling with STRIDE (Microsoft). Not checked online in this release.

## Rules for the reviewer

1. **Use the level the spec names.** The spec's section 6.8 names the ASVS version and level. Without that decision, record the open decision and stop the security checks for the feature.
2. **Map each security requirement to a check.** Every row in the threat model has a mitigation and a test that proves it.
3. **Test the trust boundaries.** Test input validation at each boundary: the request, the file, the message, and the environment variable.
4. **Test authorization, not only authentication.** For each protected action, test a user who lacks the permission, and check the response is the one the spec names.
5. **Test session handling.** Check cookie flags, expiry, logout, and session fixation, when the spec covers sessions.
6. **Test errors.** An error response must not show stack traces, secrets, or internal paths.
7. **Check secrets.** Run the secret scanner that the spec names, on the changed files. Never print a secret in a report. Report its file and line only.
8. **Check dependencies.** Run the dependency audit that the spec names. Report new vulnerable versions with the package name and the advisory ID.
9. **Run static analysis.** Run the analyzer that the spec names on the changed files.
10. **Limit the agent.** A review agent has read access and the test command only. It never changes files, pushes, or merges.
11. **Report what you did not check.** Name each check the spec requires that the review did not run, and why.
