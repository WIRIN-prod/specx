# Security standards

This file is the method for security checks in the review. It maps the OWASP Top 10:2025 to checks that a feature must pass, and it names the standards the spec must cite. Where this file does not confirm a detail, it says so, and the spec decides the detail.

## Sources

- OWASP, [Top 10:2025](https://top10.owasp.org/2025), read 2026-12-04. Confirmed category names: A01 Broken Access Control; A02 Security Misconfiguration; A03 Software Supply Chain Failures; A04 Cryptographic Failures; A05 Injection; A06 Insecure Design; A07 Authentication Failures; A08 Software or Data Integrity Failures; A09 Security Logging and Alerting Failures; A10 Mishandling of Exceptional Conditions.
- OWASP, [Top 10 for LLM Applications 2026](https://genai.owasp.org/top-10-for-llm-applications-2026/), read 2026-12-04. Confirmed names used here: LLM01:2026 Prompt Injection; LLM03:2026 Excessive Agency; LLM10:2026 Improper Output Handling. The 2025 edition numbered Excessive Agency as LLM06. Cite the edition the spec names.
- OWASP, [Application Security Verification Standard (ASVS)](https://owasp.org/ASVS/). Confirmed: version 5.0.0 is the latest stable version, dated May 2025, from the project's GitHub README. Requirement IDs use the form `v5.0.0-<chapter>.<section>.<requirement>`, for example `v5.0.0-1.2.5`. NOT confirmed in this release: the chapter list and the definition of each level (L1, L2, L3). The spec must name the level, and the verifier must read the level text from the official PDF or CSV before it cites a requirement.
- NIST, [Secure Software Development Framework, SP 800-218](https://csrc.nist.gov/Projects/SSDF). Confirmed practice groups: Prepare the Organization (PO), Protect the Software (PS), Produce Well-Secured Software (PW), Respond to Vulnerabilities (RV). NOT confirmed in this release: the PW task IDs and their text. Cite a practice only by its group until the PDF is read.
- Threat modeling by STRIDE (Microsoft). Not checked online in this release.

## 1. The rules for the reviewer

1. Use the ASVS version and level the spec names. If the spec has no level, record it as an open decision and stop the security checks for that feature.
2. Map each security requirement to one check. Each row of the threat model has a test.
3. Test each trust boundary. A request body, a file, a message, an environment variable, and an AI model's output are trust boundaries.
4. Test authorization, not only authentication. For each protected action, test a user who lacks the permission.
5. Test that errors do not leak details. The response shows the contract's message only.
6. Check secrets in changed files with the scanner the spec names. Report the file and line. Never print the secret.
7. Run the dependency audit the spec names. Report the package, the version, and the advisory ID.
8. Run the static analyzer the spec names on the changed files.
9. Give the reviewer read access and the test command only. The reviewer never edits, pushes, or merges.
10. Report each check the spec requires that did not run, with the reason, under "Not checked".

## 2. OWASP Top 10:2025 checks

For each category, the reviewer checks the listed items when the feature touches that area. A check that does not apply is marked "not applicable" with its reason.

### A01 Broken Access Control

- Each protected route returns 401 without a session, and 403 or 404 for another user's object, as the spec names.
- Object IDs in a URL are checked against the caller on the server.
- A client-side hide is not treated as an access check.
- Test the boundary: a user who has a role one level below the permission.

### A02 Security Misconfiguration

- Debug mode is off in the production configuration.
- Default credentials are not present.
- Security headers the spec names are present in responses.
- Error pages show no stack trace.
- Directory listing is off.

### A03 Software Supply Chain Failures

- Each new dependency is named in the spec, or the task is `blocked`.
- The lock file is updated in the same commit as the dependency change.
- The dependency audit runs with the tool the spec names.
- Build and release steps use the versions the spec pins.

### A04 Cryptographic Failures

- Passwords use the hashing function the spec names. Test that a stored hash does not equal the password.
- Random values for tokens come from a cryptographically secure source.
- Transport uses TLS for each external call the spec lists.
- No custom cryptography is added.

### A05 Injection

- SQL, shell, template, and HTML construction use parameters or encoding from the framework.
- Test one payload per injection class the feature accepts, for example a quote character in a search term, and check the query is not changed.
- Output rendered as HTML is encoded by default.

### A06 Insecure Design

- The threat model in the spec names a mitigation for each boundary.
- Each abuse case has a requirement and a test. Example: repeated sign-in attempts are rate limited.

### A07 Authentication Failures

- Session cookies have the flags the spec names. Test them in the response headers.
- Logout invalidates the session on the server.
- Sessions expire after the time the spec names.
- Failed sign-in does not reveal whether an account exists, when the spec requires it.
- The rate limit and lockout behave as the spec states, with the exact status codes.

### A08 Software or Data Integrity Failures

- Data from a client is not trusted for a decision the server must make, such as a price or a role.
- Serialized input is not deserialized into objects from an untrusted source.
- Updates from an external source are verified with a signature or checksum where the spec requires it.

### A09 Security Logging and Alerting Failures

- Each security event the spec names is logged: failed sign-in, access denial, and permission change.
- Logs contain the event name, the time, and the actor ID. They contain no password, token, or personal data.
- A test checks that the event appears in the log.

### A10 Mishandling of Exceptional Conditions

- Each error path returns the contract's status and message.
- When a dependency fails, the system fails closed: it denies the action rather than allowing it.
- A timeout, a null value, and an unexpected type each have a test.

## 3. AI features

When the feature sends user text to a model, calls a tool, or acts on model output, add these checks.

- LLM01:2026 Prompt Injection. Test that instructions in user input or retrieved content do not change the tool calls the feature makes. Test with a payload that asks the model to ignore its rules.
- LLM03:2026 Excessive Agency. Each tool the model can call is listed in the spec with its purpose. Each tool has the fewest permissions it needs. A high-impact action requires a human approval step that the test can see.
- LLM10:2026 Improper Output Handling. Model output is encoded or validated before it reaches a shell, a query, or an HTML page.

## 4. Reporting

For each security requirement in the spec, the report has one row:

| Requirement | Check | Method | Exit code or evidence | Result |
|---|---|---|---|---|

Under "Not checked", list each required check that did not run, with the reason. The review never reports a security check as passed when it did not run.
