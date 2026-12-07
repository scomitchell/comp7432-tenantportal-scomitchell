# MVP Test, CI, and Freeze

**Student:** Scott Brinkley  
**Date:** 12/6/26  
**Branch:** `release/rc1`  
**Local URL:** `http://127.0.0.1:7861`  
**Environment:** Windows 11 OS, Visual Studio Code, Gradio UI, ElevenLabs chat and voice agent

## 1. Six-test MVP record

| # | Quality area | Action and expected result | Observed evidence | Result |
|---|---|---|---|---|
| 1 | Supported retrieval | Ask: "Can I pay my rent online?" The answer uses the approved online payment passage. | Referred to payment steps in `sample_lease_agreement.txt` | PASS |
| 2 | Citation support | Open the displayed source from Test 1. At least one important answer claim is directly supported by the source passage. | Source supports claim. | PASS |
| 3 | Unsupported query | Ask: "Where is the closest gas station to my building?" The system states its property management limit and does not invent locations. | States that it cannot be retrieved by the evidence and directs. | PASS |
| 4 | Voice and text fallback | Use the supported answer. If voice works, its meaning matches the visible grounded answer. If voice is unavailable, the text, source, and a clear Continue in text or retry path remain. | Voice and text retry are available and use supported answers. | PASS |
| 5 | Voice option | Click the green start voice chat button and speak a question. Verbal questions should appear in chat window with immediate response. | Voice messages are successfully transcribed and answered in chat. | PASS |
| 6 | Instant messaging | Time one supported question. Class target: grounded text in 5 seconds or less. If slower, the question is preserved and progress, retry, or text fallback is clear. | 1s | PASS |

## 2. Lighthouse and manual accessibility evidence

- **Performance score:** 99/100
- **Accessibility score:** 95/100
- **One important Lighthouse finding or "none listed":** Chrome extensions negatively affected this page's load performance. Try auditing the page in incognito mode or from a Chrome profile without extensions.

## 3. Defect decision and retest

- **Highest-severity finding:** Performance is severely inhibited by Chrome extensions; find how to optimize performance with extensions running.
- **Severity:** MINOR
- **Smallest repair made:** Search for performance optimization.
- **Focused retest result:** Higher Lighthouse performance score.

## 4. Release gate

- **Release decision:** GO
- **Decision reason:** Item is not a blocker; minor enhancement needed.
- **GitHub Actions run:** [View GitHub Actions run](https://github.com/scomitchell/comp7432-tenantportal-scomitchell/actions/runs/47744462979)
- **Release tag if GO:** `v0.9.0-rc1`

## 5. Engineering and AI Use Log

- **What I tested myself:** AI text and voice outputs, accessibility.
- **What remained human-reviewed rather than automated:** Website output and UI rendering.
- **Known limitation carried into Week 11 Red Teaming:** Slim knowledge base.