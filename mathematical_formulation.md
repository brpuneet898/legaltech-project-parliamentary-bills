# Mathematical Formulation
## Clause-Grounded Temporal Reasoning for Statutory Remedies

**Project:** LegisComprehend  
**Status:** Proposed mathematical specification, v0.1 — not implemented or independently validated  
**Companion charter:** [project_proposal.md](project_proposal.md)

## 1. Problem definition

Let $B$ denote the available, version-verified text of an Indian parliamentary bill **as introduced**, $s$ a specified hypothetical fact pattern, $r$ a particular expressly provided procedural remedy, and $t$ the query time. We study the conditional operation of the proposed procedure, not current law. The supervisor's question $Q(B,s,t)$ becomes remedy-specific:

$$
Q(B,s,r,t)=(Y,\mathcal T,\mathcal E,\mathcal U).
$$

- $Y$ is a categorical answer about availability of remedy $r$ at time $t$.
- $\mathcal T$ contains decision deadlines, earliest possible and guaranteed remedy dates, limitation dates and their uncertainty.
- $\mathcal E$ is a clause-grounded evidence trace, including support, conflicting provisions and fact/assumption references.
- $\mathcal U$ records unresolved triggers, facts, interpretations, calendars, references and extraction limitations.

The proposed procedure may contain a duty to decide without an appeal permission. The model must never derive an appeal from the duty or its breach alone. A different expressly provided complaint, review or representation is a separate target $r$.

**Design decision:** begin with manually encoded, interpretable event/constraint rules; do not use a large language model to supply the legal inference. The prototype tests reasoning conditional on the encoding, not automated legal text understanding.

## 2. Source-grounded representation

### 2.1 Clause identities and source spans

Write $B=(C,M)$, where $C=\{c_1,\ldots,c_m\}$ is the indexed collection of relevant operative clauses (including definitions, provisos, schedules and cross-references), and $M$ contains bill/version and coverage metadata. Each $c_i$ has a source record:

$$
\pi(c_i)=(\text{bill ID},\text{introduced version},\text{URL},\text{PDF hash},\text{page},\text{clause},\text{span},\text{extraction hash}).
$$

The span is a half-open interval $[a,b)$ of Unicode character offsets in a versioned extracted document, paired with a verbatim excerpt and a check against the PDF page. Store the printed page number as a separate field. Every encoded legal predicate, temporal constant, rule and explicit priority must reference at least one source span. Scenario facts reference scenario IDs rather than pretending to be bill clauses.

### 2.2 Temporal-deontic event graph

Represent a bill procedure as a typed, directed hypergraph (a rule can require several antecedents):

$$
G_B=(V,\mathcal R,\prec,\pi), \qquad V=V_E\cup V_P\cup V_D\cup V_R\cup V_X.
$$

| Node type | Semantics | Examples |
|---|---|---|
| $V_E$ | Time-stamped events | Application submitted, received, acknowledged, completed, decision made, order issued, communicated, received |
| $V_P$ | Fact/eligibility predicates | Standing, jurisdiction, valid form, fee, exhaustion, extension notice |
| $V_D$ | Deontic or deeming effects | Authority's obligation, prohibition, expressly deemed refusal, expressly deemed approval |
| $V_R$ | Remedy-specific permissions | Appeal to forum F, complaint to authority G, review |
| $V_X$ | External/unknown dependencies | Unavailable prescribed rule, principal Act, calendar convention, unreadable source |

Each rule $\rho\in\mathcal R$ has an identifier, scope, conjunction/disjunction of antecedents, consequent, time constraints, applicable exceptions, priority links and evidence pointers. A rule may be expressed as

$$
\rho:\quad A_1\land\cdots\land A_k\land H_\rho \Rightarrow Z_\rho,
$$

where $H_\rho$ is the rule's temporal condition and $Z_\rho$ is an event, status, obligation or permission. Split alternatives into distinct guarded rules where practical; keep shared evidence. A rule is applicable only if its actor, procedure, authority, jurisdiction and prerequisites match the scenario. Distinguish explicit negative predicates from absence of evidence.

The relation $\rho_i\prec\rho_j$ means that $\rho_j$ overrides or qualifies $\rho_i$ in their documented overlapping scope. It does not mean that every later-numbered clause overrides an earlier one.

```mermaid
flowchart TD
    A[Introduced bill and scenario facts] --> B[Clause-grounded event and rule graph]
    B --> C[Eligibility and trigger checks]
    B --> D[Exceptions and scoped precedence]
    B --> E[Cross-reference and coverage checks]
    C --> F[Admissible temporal interpretations]
    D --> F
    E --> F
    F --> G[Decision duty and deemed outcomes]
    F --> H[Explicit remedy authorization]
    G --> I[Remedy-specific conditions and time window]
    H --> I
    I --> J[Availability, bounds, evidence and abstention]
```

## 3. Events, facts and time semantics

### 3.1 Event occurrence and knowledge

Use a discrete ordered calendar $\mathbb T$ (integer day indices for the first supported fragment). Real dates are permitted only with a source-supported or explicitly supplied computation convention. Hour-level or business-day rules require a suitable calendar and resolution; otherwise mark the affected output indeterminate.

For each event $e$, a complete trace $\omega$ assigns an occurrence time

$$
\tau_e(\omega)\in\mathbb T\cup\{+\infty\},
$$

where $+\infty$ means the event never occurs on that trace. It is not a representation of an unknown date. Define

$$
E_e(t,\omega)=\mathbf 1\{\tau_e(\omega)\le t\}.
$$

An observation that acknowledgement has not happened by $t_0$ restricts $\tau_{ack}>t_0$; it does not imply $\tau_{ack}=+\infty$. If the facts merely say that the applicant has received no answer, infer non-receipt only, not that no decision was made, unless the scenario or bill establishes the equivalence. Use separate events for decision, issuance, communication and receipt. For repeating events, identify instances and procedures; the initial implementation supports one application and one relevant instance of each event, with ambiguous repeats flagged unsupported.

Fact predicates such as eligibility are true or false in a complete trace. In the observed scenario they can be true, false or unknown. An unspecified fact is not presumed false. An obligation is normative, not a constraint that actual behavior must comply with: a trace with no decision after the deadline is allowed.

### 3.2 Admissible interpretations and continuations

Let $\mathcal I_B$ be the set of defensible encodings/readings of the relevant bill text after applying established scoped precedence. Let $\Omega(B,s)$ be the set of pairs $(i,\omega)$ of a reading and a complete fact/event trace consistent with the specified facts, sourced definitions, event semantics and constitutive rules. It also contains permitted future continuations when a timing question concerns future dates.

A reading or completion cannot add a new bill-text remedy authorization merely because the text is silent. For materially unavailable source material, use an explicit unresolved guard or unsupported-dependency flag, not invented substantive rules. A missing external condition can be irrelevant, material or blocking; it is not automatically true or false. If the relevant dependency cannot be bounded defensibly, report affected outputs as unknown instead of pretending enumeration is exhaustive.

Separate two types of variability:

1. **Epistemic/legal:** incomplete facts, unavailable referenced material, missing dates, competing defensible legal readings.
2. **Future contingency:** events may or may not occur after the observation date. Report whether future time bounds assume continued silence, a fixed acknowledgement date, or other restrictions. A legal duty to decide does not guarantee the decision will occur.

In availability queries at time $t$, scenarios must specify facts up to $t$ or leave the remaining facts open. For prospective bounds define the continuation policy explicitly (e.g., `continued_silence`, `unrestricted_future`, `fixed_events`). A continued-silence policy constrains only the stated events; it cannot silently forbid acknowledgement or deeming. A finite observation horizon is not proof that an event never occurs.

If $\Omega$ is empty because the encoded facts/rules are inconsistent, return `INDETERMINATE: INCONSISTENT_MODEL` rather than vacuously concluding that every remedy is available. If the solver cannot establish a complete, relevant model, use `INDETERMINATE: UNSUPPORTED_FRAGMENT` or an appropriate dependency/coverage reason.

### 3.3 Time arithmetic and boundary rules

For a source-supported computation convention $\kappa$, define a partial function

$$
\operatorname{end}_\kappa(u,d)=\text{last instant/day of a period of duration }d\text{ starting from event }u.
$$

The convention records the unit, inclusion/exclusion of the trigger date, calendar, holidays, rounding, and the interpretation of terms such as 'within', 'after' and 'from'. Define $\operatorname{next}_\kappa(D)$ as the first eligible instant/day strictly after a deadline $D$ where the rule requires expiry. Other boundary relations must be represented directly. If $u$, $d$ or a material component of $\kappa$ is unresolved, no unsupported exact date is returned. Relative formulas may still be reported as such.

For the synthetic examples only, assume integer calendar days, trigger day 0, a period of $d$ days ending at $u+d$, and first post-expiry day $u+d+1$. This is a declared test convention, not a default rule for Indian legislation. All interval endpoints in examples are inclusive unless explicitly stated otherwise. In production of the pilot, source-specific counting rules or unresolved dependencies must be recorded.

## 4. Decision duty, silence and express deemed outcomes

Let $g_D(i,\omega)$ be the guard for a decision duty (eligibility, authority, completion/acknowledgement and other prerequisites). Let $e_D$ be the trigger event and $d_D$ the specified period. If the guard is satisfied, the trigger occurs and the convention is known, a decision deadline is

$$
D(i,\omega)=\operatorname{end}_{\kappa_D}(\tau_{e_D}(\omega),d_D(i,\omega)).
$$

For an applicable, authorized extension, replace the duration or deadline with the specific formula prescribed by the text (not necessarily additive). If there are multiple decision duties, index them by rule and report each separately; do not merge distinct clocks.

If the duty is inapplicable or the trigger never occurs, the deadline has state `NOT_APPLICABLE` or `NOT_TRIGGERED`, respectively, not an ordinary calendar date. A trace in which acknowledgement occurs arbitrarily late may have an unbounded set of possible deadline dates; a trace in which acknowledgement never occurs has no triggered deadline. Unknown time arithmetic is an unresolved dependency, not the number $+\infty$.

Write $O_{a}(\operatorname{Decide}\;\text{by}\;D)$ for the authority's obligation. Let $e_{req}$ be the exact event that satisfies this duty, such as decision or communication. Under a post-expiry rule, the breach indicator at $t$ is

$$
\operatorname{Breach}(t)=\mathbf 1\{g_D\land D\text{ defined}\land t>D\land \tau_{e_{req}}>D\}.
$$

This identifies late performance or nonperformance; the actor may subsequently have made a decision. Continuing silence is a distinct predicate, e.g., $\tau_{e_{sil}}>t$ for the required non-occurrence event. Neither breach nor silence alone entails a remedy permission:

$$
O_a(\operatorname{Decide}\;\text{by}\;D)\land\operatorname{Breach}(t)
\;\not\Rightarrow\;P_x(\operatorname{Appeal}_r,t).
$$

A deemed refusal or approval is a constitutive rule encoded only when expressly provided. For example, with an explicit deemed-refusal clause and its guard $g_F$, one possible post-expiry rule is

$$
\tau_F=\operatorname{next}_{\kappa_D}(D)\quad\text{if }g_F\land\tau_{e_{sil}}>D.
$$

If the actual text uses a different event, instant, exception or additional condition, use that rule. A deemed approval $\tau_A$ is distinct from $\tau_F$. An express deeming rule does not automatically create an actual written order, service event or right of appeal. A later decision does not automatically cancel a deemed effect unless the encoding supports that consequence. Unsupported transitions are flagged.

## 5. Explicit remedy authorization

Represent each expressly provided route $r$ by one or more authorization rules $j\in J_r$. Each has an identified forum, remedy type, actor, scope, prerequisite guard $g_j$, triggering event/condition $h_j$, time-window predicate $W_j$, and exception/defeater predicate $b_j$ after priority resolution. Conditions may depend on $t$. For a complete trace and resolved reading, define

$$
A_{r,j}(i,\omega,t)=\mathbf 1\{g_j(i,\omega,t)\land h_j(i,\omega,t)\land W_j(i,\omega,t)\land\neg b_j(i,\omega,t)\}.
$$

$$
A_r(i,\omega,t)=\bigvee_{j\in J_r(i)} A_{r,j}(i,\omega,t).
$$

The model never creates $J_r$ from a deadline obligation alone. A direct appeal against failure to decide can be authorized without a deemed refusal if the text expressly covers inaction. A route against an actual written order must not accept a deemed refusal unless the applicable authorization or deeming language supports that equivalence.

For a simple window, use

$$
W_j(t)=\mathbf 1\{L_j\le t\le U_j\},
$$

where $L_j$ is the first filing day and $U_j$ the last filing day, computed from the respective triggers and source-specific conventions. More complex conditions (e.g., prerequisite exhaustion after expiry, a temporary bar, multiple windows, discretionary condonation) are Boolean guards or separate conditional windows. If no filing limit is specified in adequately reviewed text, report `NO_EXPRESS_LIMIT`, not an assurance of legally unlimited filing. A conditional extension/condonation is not a guaranteed entitlement; model the required decision as a separate event/guard. Do not collapse a union of disjoint windows to a single continuous interval.

## 6. Query labels: possible versus necessary availability

For the relevant nonempty, adequately covered model, define

$$
\operatorname{Poss}_r(t)=\exists(i,\omega)\in\Omega:\ A_r(i,\omega,t)=1,
$$

$$
\operatorname{Nec}_r(t)=\forall(i,\omega)\in\Omega:\ A_r(i,\omega,t)=1.
$$

Use a satisfiability test on both the availability claim and its negation: $P=\operatorname{SAT}(\Omega\land A_r(t))$, $N=\operatorname{SAT}(\Omega\land\neg A_r(t))$. This avoids treating one successful interpretation as proof of a right. A negative claim likewise needs support; lack of a retrieved clause is not proof of no authorization.

| $P$ | $N$ | Label / interpretation |
|---|---|---|
| yes | no | `AVAILABLE` — necessary availability at the query time |
| no | yes | `NOT_AVAILABLE` — impossibility at that time for the expressly represented target route |
| yes | yes | `INDETERMINATE` — a witness and counterexample exist |
| no | no | `INDETERMINATE` — inconsistent model |
| unknown | any (or vice versa) | `INDETERMINATE` — unresolved computation or material dependency, unless an independently sufficient sourced proof establishes the answer |

`NO_EXPRESS_REMEDY` is a separate source-level conclusion, not merely the case $P=\text{no}$. It requires a manually checked coverage record for all relevant authorization, definitions, exceptions and cross-references, no express target authorization and no unresolved material source capable of changing that finding. Apply it before the temporal availability table when this condition holds. If an express route exists for actual decisions but excludes silence, use `NOT_AVAILABLE` for the silent scenario rather than saying that no appeal exists. When coverage is insufficient, do not treat an empty $J_r$ as conclusive. All conclusions are limited to the introduced bill and specified remedy.

### Epistemic safety

A supported answer may be possible even with an unresolved dependency if it cannot affect the conclusion (e.g., a known-false mandatory written-order prerequisite and no alternative route). The solver must document the dependency-irrelevance argument. Otherwise retain both admissible alternatives or abstain. A finite enumeration of guessed legal readings is not a proof that all legally plausible interpretations were considered; source-level interpretation validation is a separate gate.

## 7. Four separate temporal quantities

### 7.1 Decision deadline

Report the applicable $D$ from Section 4 as exact, conditional expression, bounded set/range, unbounded finite possibilities, not triggered, not applicable or unknown. Across traces, report the set of deadline states and any supported extrema of the defined dates. Never silently drop the no-trigger traces when asserting a guaranteed deadline.

### 7.2 Earliest possible appeal date

Fix a time search domain $\mathbb T_s$ beginning at the procedure's stated origin (or explicitly report a prospective query domain starting at $t_0$). Let the availability set on a trace be

$$
S_r(i,\omega)=\{u\in\mathbb T_s:A_r(i,\omega,u)=1\}.
$$

Define the possible-availability set and earliest possible date:

$$
S_r^{\exists}=\bigcup_{(i,\omega)\in\Omega} S_r(i,\omega),\qquad
E_{\mathrm{poss}}=\min S_r^{\exists}.
$$

If the union is empty and the analysis is complete, there is no possible date under the stated scenario. If the solver or source does not determine the union, report `UNKNOWN`; absence in a truncated horizon is not nonexistence. In the initial discrete, lower-bounded domain every nonempty set has a minimum.

### 7.3 Earliest guaranteed appeal date (pointwise guarantee)

Define the guaranteed-availability set

$$
S_r^{\forall}=\bigcap_{(i,\omega)\in\Omega} S_r(i,\omega),\qquad
E_{\mathrm{guar}}=\min S_r^{\forall}.
$$

This is the earliest common date on which the remedy is available under every admissible reading and continuation. It need not exist even when every trace eventually permits an appeal. This definition is a proposed explicit convention for the supervisor to review; it is stronger than an eventual-opening guarantee.

For clarity also define the pathwise first date $e_r(i,\omega)=\min S_r(i,\omega)$ when nonempty and $+\infty$ when the set is provably empty. The worst-case first-opening bound is

$$
G_{\mathrm{by}}=\sup_{(i,\omega)\in\Omega} e_r(i,\omega).
$$

A finite $G_{\mathrm{by}}$ means every trace has opened the remedy by that day, not that it remains open then. If a trace never opens or first-opening dates are unbounded, $G_{\mathrm{by}}=+\infty$, i.e., no finite guaranteed-by date. If a required trace set is unresolved, the bound is unknown. Store this optional diagnostic separately from $E_{\mathrm{guar}}$.

For nonempty guaranteed and possible sets, $E_{\mathrm{poss}}\le E_{\mathrm{guar}}$, since the intersection is a subset of the union. Under complete traces, $G_{\mathrm{by}}\le E_{\mathrm{guar}}$ whenever the common-date guarantee exists. Equality need not hold; if each trace has a permanently open window after its first date, finite $G_{\mathrm{by}}$ coincides with the earliest common date in the integer-day model.

### 7.4 Last filing date / limitation period

For each authorized route and applicable trace, report the explicit limitation endpoint(s) $U_j(i,\omega)$ and the triggering event. Distinguish a limitation period's end from the last actual available day $\max S_r(i,\omega)$: another bar may close the route earlier. Report both if determined and materially different. The last actual day can be derived only for a nonempty availability set with a finite maximum; it must not be fabricated when the route never opens.

Across traces, report possible endpoints/ranges and guaranteed-safe filing windows $S_r^{\forall}$ when computable. Do not present $\max U_j$ across traces as a safe filing date. If no express limitation exists, a model's unbounded window under a complete bill-text abstraction must be labelled `NO_EXPRESS_LIMIT` rather than 'unlimited under actual law'. Conditional condonation/extension gets its own guard and bounds. Report all disjoint intervals where feasible.

### 7.5 Output encoding of time states

| State | Meaning |
|---|---|
| `EXACT` | One supported date, with convention and trigger established |
| `BOUNDED` | Supported finite possibilities or range, with any gaps or conditions retained |
| `CONDITIONAL` | Symbolic expression dependent on a named fact/event/condition |
| `UNBOUNDED` | No finite bound, established in the model (not merely unknown) |
| `NO_DATE` | Relevant date provably does not exist (e.g., no common availability day) |
| `NOT_TRIGGERED` / `NOT_APPLICABLE` | Clock not started or rule inapplicable in the relevant trace/scenario |
| `NO_EXPRESS_LIMIT` | No limitation stated for the route after relevant coverage review |
| `UNKNOWN` | Missing source/fact/convention, unsupported computation or inconclusive reasoning |

Use tagged JSON objects, not literal JSON Infinity or an overloaded null. A multi-trace result can contain both a range and `NOT_TRIGGERED` possibilities. Record the assumptions, continuation policy, domain, and whether a search is horizon-limited alongside each result.

## 8. Exceptions, priority and cross-references

A default rule and an exception must be scoped to the same procedure and affected conclusion. Example structure:

$$
\rho_0:g\Rightarrow d_D=30,\qquad
\rho_1:g\land x\Rightarrow d_D=45,\qquad \rho_0\prec\rho_1.
$$

The override applies only when $x$ is true (e.g., valid timely extension with required written notice). When $x$ is unknown, preserve both alternatives if both are textually supported. A separate prohibition on appeal cannot be modelled as simply a longer decision period.

Priority policy for the supported fragment:

1. Resolve referenced definitions, actor/jurisdiction and scope before rule application.
2. Apply explicit overriding, subject-to, proviso or exception relationships only within their documented scope. Record the clause establishing each relationship and the guard. Do not assume general interpretive maxims resolve every conflict.
3. A rule is defeated only by a higher-priority applicable rule with a conflicting consequent within that scope. For the prototype, require a finite acyclic dependency/priority graph and evaluate applicable undefeated higher-priority rules before lower-priority ones. A narrower exception may change just one duration or condition, not the entire procedure.
4. Preserve unresolved conflicts as alternative readings if defensible; flag priority cycles or unsupported interpretations for abstention/manual review. Do not use arbitrary clause order or retrieval score as legal priority.
5. Resolve internal cross-references to exact introduced-version clauses. Mark unavailable external rules, unprovided principal-Act text, delegated calendars, or unreadable spans as unresolved. Propagate only material dependencies to affected outputs; retain unaffected conclusions if justified.

The first solver handles only the explicitly supported fragment. Recursive statutory definitions, multiple interacting proceedings, uncertain time units/calendars, and complex discretionary standards may require a richer model. Record these limitations rather than forcing a reduction that changes legal meaning.

## 9. Hand-checkable solver and computational method

### 9.1 Temporal constraint representation

For integer times and known day conventions, temporal relations can be expressed as difference constraints. For example, a decision deadline exactly 30 days after receipt is

$$
\tau_D-\tau_{rec}\le30,\qquad \tau_{rec}-\tau_D\le-30.
$$

For post-expiry day, $\tau_F=\tau_D+1$. For an order requirement at time $t$, $\tau_{written}\le t$ (plus occurrence). Strict inequalities convert to integer non-strict bounds, e.g. $t>D$ iff $D\le t-1$. Anchor relative dates to a zero node or specified scenario origin.

For a fixed Boolean branch in which all participating events occur, constraints $x_v-x_u\le k$ form weighted edges $u\to v$ of weight $k$. A negative cycle means inconsistency; standard shortest-path difference-constraint algorithms can check feasibility and derive finite relative bounds where paths exist. Do not put $+\infty$ event times into ordinary subtraction: use a separate occurrence Boolean and conditional constraints. Non-occurrence guards and exceptions introduce disjunctions across branches; general calendar rules are outside the pure difference-constraint fragment unless explicitly converted.

A tiny baseline can enumerate finite Boolean/reading branches and solve each with difference constraints (or direct integer interval arithmetic for acyclic chains). Enumeration may be exponential in the number of branches; a fixed branch can be checked in $O(|V||E|)$ with Bellman–Ford. No claim of tractable general legal inference is made. A later SMT implementation is optional, not needed for the sprint.

### 9.2 Proposed algorithm

```text
INPUT: bill manifest, source-anchored rule graph, scenario s,
       target remedy r, query time t, temporal domain/policy

1. Check introduced version, source spans, relevant coverage and schema.
2. Ground actor, jurisdiction, prerequisites, triggers and fact observations.
3. Identify explicitly authorized routes of type r; review all relevant
   alternative authorizations and unresolved dependencies.
4. Build admissible branches for supported readings, unknown guards and
   event occurrence/non-occurrence. Resolve explicit scoped precedence.
5. For each feasible branch:
     a. Solve time constraints; record inconsistencies and unknowns.
     b. Derive decision deadline(s), breach and explicit deemed outcomes.
     c. Derive remedy permissions using authorization + prerequisites +
        triggering event + temporal window - applicable defeaters.
     d. Check feasibility of availability and nonavailability at t.
     e. Compute feasible date sets / symbolic bounds where supported.
6. If source coverage establishes no express target remedy, report that;
   else combine feasible branches using the P/N query table.
   An empty/incomplete model is not proof of a negative or positive.
7. Aggregate union/intersection of availability sets, deadlines,
   limitation dates and first-opening bounds where exact computation is
   supported; otherwise report conditional/unknown/horizon-limited results.
8. Attach rule IDs, exact source spans, facts, priorities, unresolved
   dependencies and witness/counterexample traces; check trace integrity.
OUTPUT: deterministic structured answer with reason codes and evidence.
```

For a fixed query time, solve existence of $A_r(t)$ and $\neg A_r(t)$ rather than enumerating all calendar dates. For temporal sets, finite-branch projections onto the query-date variable give possible dates; guaranteed dates are the domain minus dates for which a counterexample is feasible. Compute by projecting the availability and nonavailability formulas with all other trace variables existentially quantified. In the discrete difference-constraint fragment, each feasible conjunctive branch projects to an interval (possibly unbounded); combine intervals as unions, complements and intersections without filling gaps. If a branch cannot be represented as such, split it only when semantics are preserved, or abstain on the unsupported temporal bound.

For the sprint, a simpler finite-horizon enumerator is acceptable as a test tool if the horizon is explicit. It may prove existential witnesses or finite-horizon results; it must not infer infinite-horizon nonexistence or unboundedness from failure to find a date. Use symbolic constraints to establish such claims (e.g., absence of a finite upper bound for acknowledgement) or return `UNKNOWN`. No actual solver or benchmark has been run in preparing this specification.

### 9.3 Conditional soundness properties

**Proposition 1 (query soundness relative to the model).** Assume a faithful encoding of all relevant text and readings, complete scenario/continuation semantics, a nonempty admissible model set, and exact satisfiability checks. If $P$ holds and $N$ does not, every admissible completion satisfies $A_r(t)$. If $P$ does not hold and $N$ holds, none satisfies it.

*Proof.* A counterexample to the first statement would be a satisfying model of $\Omega\land\neg A_r(t)$, contradicting $N=\text{no}$. A counterexample to the second would satisfy $\Omega\land A_r(t)$, contradicting $P=\text{no}$. Both satisfiable implies competing completions and neither determinate conclusion follows. This is a model-relative logical result, not independent legal validity. QED.

**Proposition 2 (no deadline-only appeal inference).** Under the stated rule grammar, an obligation or breach cannot derive $A_r$ unless at least one express authorization rule for $r$ is present and applicable.

*Proof.* Every disjunct defining $A_r$ is an authorization rule with all guards satisfied. A duty/breach rule has no remedy-permission consequent; it can supply an antecedent only for a separately authorized route. With no such disjunct the modeled permission cannot be derived. The source-level absence conclusion still requires a coverage audit. QED.

**Proposition 3 (monotonicity of knowledge refinement).** If new facts only restrict a fixed nonempty model set $\Omega'\subseteq\Omega$ without changing the rule semantics, possible-availability sets can only shrink and guaranteed-availability sets can only grow.

*Proof.* A union over fewer sets cannot grow; an intersection over fewer sets cannot shrink. Adding a new legal interpretation, correcting a rule, or changing future assumptions is not pure restriction and need not obey this property. QED.

**Corollary (unbounded trigger).** If acknowledgement is required, can occur arbitrarily late, and no other independent route exists, then no finite common appeal date is guaranteed merely from submission under a route opening only after the acknowledgement-based deadline. For any candidate day $t$, an admissible continuation with acknowledgement after $t$ keeps the appeal unopened at $t$. A never-acknowledged trace supplies a stronger counterexample if allowed. This does not assert an actual authority will delay forever.

## 10. Synthetic hand-checkable adversarial cases

These invented clauses are unit-test fixtures, NOT real bills or legal citations. For all fixtures below, assume the hypothetical procedure is operative, applicant eligible, relevant source coverage complete except where expressly marked, no competing remedies unless noted, integer calendar-day convention from Section 3.3, submission/receipt at day 0, and continued nondecision/noncommunication through the queried interval unless a different fact is stated. Each fixture lists the apparent interpretation, counterinterpretation and expected model result. Actual 5–10 examples from 3–5 verified introduced bills are still required.

### A. Express deemed refusal and appeal

- Synthetic A1: authority shall decide within 30 days of receipt.
- A2: no decision by expiry is deemed refusal on the next day.
- A3: applicant may appeal a deemed refusal beginning on the deemed-refusal day and through 15 days after that day (inclusive).
- Apparent reading: appeal opens after the decision deadline. Counterreading: a written order is required; A3 expressly covers deemed refusal and no such extra requirement exists in this fixture.
- $D=30$, $\tau_F=31$, $S=[31,46]$, $E_{poss}=E_{guar}=31$, last filing day 46. Day 30 `NOT_AVAILABLE`; day 31 and 46 `AVAILABLE`; day 47 `NOT_AVAILABLE`.

### B. Decision deadline without appeal against silence

- B1: decide within 30 days of receipt. B2: no appeal authorization anywhere in the fully checked synthetic bill.
- Apparent reading: missing the deadline enables appeal. Counterreading: a decision obligation is not permission. Resolution: $D=30$; breach at day 31; `NO_EXPRESS_REMEDY` for statutory appeal after the coverage check. Appeal dates `NO_DATE` within this model. If coverage is missing, instead `INDETERMINATE`.

### C. Written-order-only appeal

- C1: decision due within 30 days. C2: appeal only upon receipt of a written adverse order, within 20 days after receipt (receipt day eligible). No deeming or independent inaction route.
- Apparent reading: delay is an adverse decision. Counterreading: C2 requires receipt of an actual written order, not silence.
- On day 31 with no order received, `NOT_AVAILABLE`, $D=30$. Under continued non-receipt there is no appeal date. Under unrestricted future receipt, if day 32 is the earliest possible receipt, first possible filing is day 32, no finite guaranteed date without a receipt bound; if received on day 40, window is days 40–60. These are different continuation policies, not contradictory answers.

### D. Unbounded acknowledgement trigger

- D1: an authority shall decide within 30 days of acknowledgement. D2: express deemed refusal after expiry if no decision. D3: appeal a deemed refusal on its date through 10 days thereafter. D4: no time bound for acknowledgement (complete synthetic text checked).
- Apparent reading: appeal is available 31 days after submission. Counterreading: acknowledgement, not submission, triggers the clock.
- With acknowledgement fixed at day 5, $D=35$, appeal window $[36,46]$. With unknown acknowledgement $a\ge0$ and no information on whether it occurred, conditional deadline $a+30$ and conditional appeal $[a+31,a+41]$; earliest possible date 31, no common guaranteed date or finite worst-case opening. Day 31 `INDETERMINATE` (acknowledgement at day 0 versus later/never). If facts instead establish no acknowledgement by day 31, day 31 is `NOT_AVAILABLE`; earliest possible future acknowledgement day 32 gives earliest possible appeal day 63. No precise guaranteed deadline from submission.

### E. Applicable proviso / extension

- E1: decision due in 30 days. E2: valid notice before expiry extends the period to 45 days for a specified class. E3: expressly appeal against inaction after expiry through 10 days after the first eligible day.
- Apparent reading: always day 31. Counterreading: a valid extension changes the clock; eligibility and notice matter.
- Known valid extension: $D=45$, $S=[46,56]$, day 31 `NOT_AVAILABLE`. Known no extension: $D=30$, $S=[31,41]$, day 31 `AVAILABLE`. Unknown extension validity: day 31 `INDETERMINATE`; possible earliest 31, worst-case first opening 46, **no common guaranteed date** because $[31,41]\cap[46,56]=\varnothing$. This counterexample shows why latest possible opening is not earliest guaranteed availability.

### F. Material unavailable external rule

- F1: decide within 30 days of receipt. F2: appeal against failure to decide after expiry provided a prescribed eligibility condition holds; delegated rule not supplied.
- Apparent reading: express appeal means any applicant may appeal on day 31. Counterreading: the prescribed condition may not hold; it is material.
- $D=30$ is determined; day 31 `INDETERMINATE: EXTERNAL_RULE`; no exact unconditional appeal window. A conditional statement may say that expiry has occurred and an appeal is authorized subject to the unavailable eligibility condition and any unresolved limitation. If the dependency cannot be defensibly bounded, both dates and affected availability remain unknown rather than guessed.

### G. Deemed approval (additional negative)

- G1: decision due in 30 days. G2: silence after expiry expressly deems application approved. G3: appeal only an express refusal communicated in writing.
- Apparent reading: any deemed outcome is appealable. Counterreading: approval differs from refusal, and G3 requires a communicated express refusal.
- Day 31 deemed approval, not deemed refusal; `NOT_AVAILABLE` for that appeal under continued silence. No inferred alternative remedy.

### H. Decision versus communication (additional boundary)

- H1: authority shall make a decision by day 30. H2: appeal within 10 days of communication of an adverse written order, communication day eligible.
- Scenario: decision made on day 29, communicated day 35. Apparent reading: no answer by day 31 means breach. Counterreading: H1 concerns decision, not communication.
- No breach of H1; day 31 `NOT_AVAILABLE`; first appeal day 35 and last 45 if other prerequisites hold. If communication date unknown, retain the conditional window, not an invented date from the decision.

## 11. Schema design for the next sprint step

The following is a design sketch, not the promised executable JSON Schema. Day 2–3 must create and test `schema/case.schema.json`, with type constraints and validation of references. The IDs and dates here are synthetic.

```json
{
  "case_id": "synthetic-A",
  "source_kind": "synthetic_test",
  "bill": {"id": "SYN-A", "version": "synthetic", "official_url": null},
  "coverage": {"target_remedy_reviewed": true, "unresolved_refs": []},
  "query": {"remedy_id": "appeal_A", "time_day": 31},
  "scenario": {
    "actor_id": "applicant_1",
    "authority_id": "authority_1",
    "facts": {"eligible": true, "jurisdiction_ok": true},
    "events": {"receipt": {"status": "occurred", "day": 0},
               "decision": {"status": "not_occurred_through", "day": 31}},
    "continuation_policy": "continued_nondecision"
  },
  "calendar": {"unit": "day", "convention_id": "synthetic_end_u_plus_d"},
  "rules": [
    {"id": "A1", "kind": "duty", "source_ids": ["S1"],
     "trigger_event": "receipt", "duration_days": 30,
     "required_event": "decision"},
    {"id": "A2", "kind": "deeming", "source_ids": ["S2"],
     "trigger_rule_id": "A1", "effect": "deemed_refusal",
     "condition": "no_decision_by_deadline", "offset_days": 1},
    {"id": "A3", "kind": "permission", "source_ids": ["S3"],
     "remedy_id": "appeal_A", "forum_id": "appellate_authority_1",
     "trigger_event": "deemed_refusal", "window_offsets_days": [0, 15],
     "prerequisites": ["eligible", "jurisdiction_ok"], "exceptions": []}
  ],
  "source_spans": [
    {"id": "S1", "synthetic_clause": "A1"},
    {"id": "S2", "synthetic_clause": "A2"},
    {"id": "S3", "synthetic_clause": "A3"}
  ],
  "expected": {
    "status": "AVAILABLE",
    "decision_deadline": {"state": "EXACT", "day": 30},
    "earliest_possible": {"state": "EXACT", "day": 31},
    "earliest_guaranteed": {"state": "EXACT", "day": 31},
    "guaranteed_by": {"state": "EXACT", "day": 31},
    "last_filing_date": {"state": "EXACT", "day": 46},
    "supporting_rule_ids": ["A1", "A2", "A3"]
  }
}
```

For actual pilot cases require non-null official URL, bill identity/introduced verification, PDF page(s), clause labels, verbatim excerpts, source offsets, hashes, and annotation metadata. Define typed expression trees for guards and temporal constraints (no arbitrary code evaluation), explicit priority edges, external references, coverage records, competing interpretations and expected human resolutions. Separate expected annotations from solver outputs to prevent label leakage. Record annotator role and provisional status. Use stable IDs for actors, events, remedy routes, source spans and interpretation branches; ensure all references resolve or are explicitly unresolved.

A result record must include status and reason codes (`NO_EXPRESS_AUTHORIZATION`, `ORDER_REQUIRED`, `TRIGGER_UNKNOWN`, `NOT_YET_TRIGGERED`, `LIMIT_EXPIRED`, `EXCEPTION_UNRESOLVED`, `EXTERNAL_RULE`, `TIME_CONVENTION_UNKNOWN`, `SOURCE_COVERAGE_INCOMPLETE`, `CONFLICTING_READINGS`, `INCONSISTENT_MODEL`, `UNSUPPORTED_FRAGMENT`, etc.), times with tagged states, the continuation policy, applied/defeated rules, exact evidence, counterexample/witness when supported, and unresolved inputs. Negative conclusions need evidence too; for `NO_EXPRESS_REMEDY`, provide a coverage/review record rather than fabricate a clause saying no appeal exists.

## 12. Validation plan for the mathematical baseline

Run the eight synthetic fixtures plus tests for boundary days, false/unknown prerequisite, missing cross-reference, inconsistent constraints, multiple routes, priority conflict, missing coverage, unbounded/no trigger, disjoint intervals, citation trace integrity and repeatability. Add paired counterfactual tests changing one guard or trigger while keeping other facts fixed. Manually derive expected results before running the solver. Test extraction/encoding separately from inference; failure in the former cannot be concealed by a passing unit test.

For the actual 5–10 introduced-bill examples, compare the solver against manually checked, explicitly provisional interpretations. Record mismatch categories: source/version, extraction, rule encoding, legal interpretation, time arithmetic, exception priority, authorization, abstention, and evidence trace. Document strongest apparent interpretation and counterinterpretation for each case. A reproducible script, dependency versions, run instructions, inputs, outputs and test logs are Day 3–4 work, not completed here.

## 13. Candidate scientific contribution and statistical evaluation

The proposed mathematical contribution is the joint, source-grounded representation of remedy permission, time windows and admissible interpretations/continuations, and the computation of possible and guaranteed sets with auditable abstention. Deontic reasoning, temporal graphs and difference constraints are established ideas; their combination for this particular task is a **candidate** contribution, not a verified novelty claim. A literature review and independent evidence are necessary before a novelty claim.

A later powered validation study must test incremental value relative to retrieval/rule-only, direct LLM and retrieval-augmented baselines. Compare also a version without joint temporal constraints and a version that forces a determinate answer (ablation, not a deployed system). Distinguish oracle encoding from an end-to-end extraction pipeline and report information-access differences. Freeze the metrics and sampling plan before evaluation.

Example metrics (definitions for planning, not frozen primary endpoints):

- Class-wise precision and recall for the four labels. Treat reference `INDETERMINATE` as an explicit class, not automatically an error or a missing label.
- False-positive appeal claim rate $FP_A/N_{\neg A}$, where $FP_A$ counts predicted `AVAILABLE` on reference non-available/no-express/indeterminate cases and $N_{\neg A}$ counts those reference cases; report the indeterminate subset separately as unsupported affirmative claims. Also report precision among affirmative predictions.
- Citation support accuracy: proportion of conclusions with correct, sufficient, exact supporting clauses and no material missed defeater; evaluate span/claim correctness as well as completeness against adjudicated evidence.
- Exact-date error and mean absolute day error for jointly determinate finite dates, accompanied by denominator and rate of unsupported finite dates, missing bounds and incorrect time states. For finite intervals report endpoint errors and overlap; evaluate disjoint sets and unbounded/no-date/unknown states separately. Avoid hiding missing predictions through conditional timing metrics alone.
- Correct abstention = fraction of reference-indeterminate cases answered indeterminate; coverage = fraction of cases assigned a determinate label. Report erroneous abstention on determinate reference cases and risk among covered cases.

Use at least two independent blinded qualified legal readers, record agreement and adjudication, group duplicates/near-duplicates, split at bill/family level, and retain untouched test bills. Report bill-clustered uncertainty (e.g., stratified bill-level bootstrap for paired model differences if supported by the design) and rare-class results. A future sample-size calculation needs prevalence, target effect/precision, class allocation, expected intra-bill dependence and independent bill counts; do not derive a performance claim from the synthetic fixtures or 5–10 sprint cases. No probability scores are produced in this formulation; calibration becomes mandatory if later issued. See the charter for all gates.

## 14. Open decisions and limitations

- The pointwise definition of earliest guaranteed appeal date and the separate worst-case opening bound are proposed design choices; confirm with the supervisor and legal readers.
- The initial single-application, integer-day, finite-branch, acyclic-rule fragment is deliberately limited. Source-specific calendar conventions, discretionary standards, recursive references and unsupported event interactions require extension or justified abstention.
- The admissible interpretation set and coverage record depend on accurate, legally defensible manual encoding. Mathematical soundness relative to that encoding is not proof of doctrinal validity or source completeness.
- No actual bill has been selected or annotated in this document. All worked examples are synthetic, and none is a claim about binding Indian law. No independent expert validation, corpus audit, literature-based novelty validation, implementation, statistical test or empirical result is claimed.

**Immediate next step:** verify 3–5 introduced bills, create the provisional annotated cases, then implement and manually check the limited solver and schema. A four-day feasibility result may support a decision to design further validation; it does not authorize scaling or establish legal, statistical or scientific validity.
