# How to choose what to test

**What first**
1. **Risk = likelihood × impact.** Highest first and deepest. Bugs cluster, so raise any branch that broke before.
2. **Retest list, RCRCRC:** Recent, Core, Risky, Configuration-sensitive, Repaired, Chronic.
3. **Find gaps with SFDIPOT:** Structure, Function, Data, Interfaces, Platform, Operations, Time. An empty line is an untested area.
4. **Check against ISO/IEC 25010:2023:** functional suitability, performance efficiency, compatibility, interaction capability, reliability, security, maintainability, flexibility, safety.

**How deep**
5. **Group inputs that should behave alike;** test one per group, invalid groups too.
6. **At each limit test three values:** just below, on, just above. Two can miss a wrong comparison.
7. **Counts: 0, 1, many, maximum.**
8. **Combine conditions in pairs.** Most failures come from one or two factors, fewer from three or more, none seen above six. Cover every pair of browser, theme, language, role and size; use three-way for money, access and data loss (judgement). Pairs do not catch everything.
9. **Depth (judgement):** quick = the variations marked `*`, under one condition; standard = every variation, under the main conditions; full = every variation, with the conditions paired.

**Is it a bug?**
10. **Run a control:** same steps where it should work (other account, browser, file, build). If that fails too, suspect the test. Repeat in a clean session; change one thing at a time. At Google about 84% of pass-to-fail changes involved a flaky test.
11. **Prove the check can fail** on a known bad case. (judgement)
12. **Name the oracle (FEW HICCUPPS):** what does it disagree with? Familiar problems, explainability, world, history, image, comparable products, claims, user desires, product itself, purpose, statutes and standards. For usability, use the ten NN/g heuristics.

**How bad, and where else**
13. **Severity = harm to the user** (judgement scale): critical = money, data or privacy lost, or nobody can continue; high = main task blocked; medium = a way round exists; low = cosmetic. List "not reachable by a normal user" apart.
14. **One bug, whole family:** test the broken rule everywhere it applies before testing other rules nearby. (judgement, from clustering)
15. **Explore with a charter,** fixed time, then a debrief: "Explore (area) with (data, tool, condition) to discover (problem)." Pattern credited to Hendrickson's *Explore It!* (unverified).
16. **Refresh the tree.** Repeated tests find fewer new bugs; add each surprise as a variation.
