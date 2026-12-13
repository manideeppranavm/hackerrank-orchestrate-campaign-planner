# Evaluation

## case_36: fail
- `unsupported_semantic_claim`: The plan proposes allocating the budget to ad_09 based on net fulfilled units, but the request asks to calculate value using the signed contribution per qualifying unit ($22 for ad_09 and $25 for ad_11) multiplied by the net fulfilled units (280 for ad_09 and 224 for ad_11). For ad_09: 280 * $22 = $6,160. For ad_11: 224 * $25 = $5,600. Thus ad_09 leads in net value. However, the plan's decision metrics json leaves the primary net_value value null instead of computing the correct dollar totals, and the rationale fails to provide the requested signed contribution calculation.

## case_37: pass
- No deterministic validation issues.

## case_38: pass
- No deterministic validation issues.

## case_41: pass
- No deterministic validation issues.

## case_43: pass
- No deterministic validation issues.

## case_44: fail
- `unsupported_semantic_claim`: The plan failed to calculate net value using the signed contribution per qualifying unit ($22 for ad_50 and $25 for ad_51) as requested. Instead, it reported raw unit counts (200 and 160) under the primary metric net_value.

## case_46: pass
- No deterministic validation issues.

## case_47: pass
- No deterministic validation issues.

## case_48: fail
- `unsupported_semantic_claim`: The proposed comparison arm in the plan has a null comparison_id and status 'proposed', but a completed comparison ab-test_48 is already analyzed and documented in the evidence. Furthermore, the decision rule for the proposed comparison ('Run starter test before submitting review and adopt variant if cost per outcome improves further') lacks the required conditional instruction that the assigned change passes and the review is submitted.

## case_49: pass
- No deterministic validation issues.

## case_50: fail
- `unsupported_semantic_claim`: The plan's comparison is proposed with a null comparison_id, null decision and null estimated cost, whereas deterministic allocation and comparison validation require a fully specified test comparison or proper comparison definition when testing is evaluated.

## case_52: pass
- No deterministic validation issues.

## case_54: fail
- `unsupported_semantic_claim`: The plan allocates budget across multiple ads (ad_41 and ad_42), whereas the prompt specifies that Samsung can take exactly *one* California Fold8 switcher booking (no partial blocks, book at most one complete block at its signed amount).
- `unsupported_semantic_claim`: The rationale states that Ad 42 wins California booking support, but the allocation includes both ad_41 ($89) and ad_42 ($71), contradicting the prompt instruction to choose one signed booking and book at most one complete block without partial blocks.

## case_55: fail
- `unsupported_semantic_claim`: The plan proposes a comparison between ad_46 and ad_47 with a null comparison_id, null estimated cost, null available test budget, and null fits_budget, which is incomplete for a comparison arm.
- `unsupported_semantic_claim`: The comparisons_json structure lacks proper comparison metadata and estimated costs required when evaluating test performance.

## case_57: pass
- No deterministic validation issues.

## case_58: fail
- `unsupported_semantic_claim`: The plan correctly identifies that treatment outcomes for ad_184 are pending publication verification and that primary outcomes for control ad_131 are confirmed, but does not provide a complete reconstruction of the assigned-arm readout or specify when the settlement is expected.

## case_59: fail
- `unsupported_semantic_claim`: The plan proposes a creative recommendation and comparison test referencing peer ad ad_105 (a Gong cha Vietnam mint series offer), which is a peer-only offer not present in CHAGEE's campaign brief or own ads. CHAGEE eligibility must be established by the client's own brief or ads rather than peer offers.

## case_60: fail
- `unsupported_semantic_claim`: The creative recommendation proposes ad copy for ad_71 ('Near a participating Amul parlour in Nashik? Drop in to see the scoops and treats available in store.') that belongs to ad_72 rather than ad_71. Ad 71's actual copy is 'In Panchvati, Nashik? Visit the Amul Scooping Parlour and pick a flavour at the counter.'

## case_61: fail
- `unsupported_semantic_claim`: The plan proposes changing the ad copy of ad_63 to match ad_64, but ad_63 and ad_64 are separate creative variants. Furthermore, the plan's proposed comparison references an uncompleted comparison_id (null), which is invalid for a structured test proposal.

## case_62: fail
- `unsupported_semantic_claim`: The plan's rationale falsely claims that 'Zero new spend is allowed due to local operational limits' and proposes incorrect creative recommendations referencing ad_136 copy as a CTA/condition without justification, whereas deterministic validation confirms the budget allocation of $62.00 to ad_136 is valid and successful.

## case_63: fail
- `unsupported_semantic_claim`: The plan proposes allocating budget between ad_28 and ad_29, but the question asks 'Which produces more completed four-line households before the cutoff for this offer? ... Book at most one complete block at its signed amount. No partial blocks.' The plan violates the booking constraint by splitting budget or proposing test allocations across multiple blocks rather than selecting one complete signed block.

## case_64: fail
- `unsupported_semantic_claim`: The plan's rationale claims that Ad 131 features views-without-conversions copy ('Matches the requested views-without-conversions creative and copy placement approval condition'), but inspecting ad_131 shows its copy is 'New to LinkedIn Campaign Manager? Use the sandbox exercise to take your first campaign from draft to published.' (which is the designed-to-work / draft-to-published copy). Ad 132 and Ad 134 are the ones featuring the '3M+ views and no conversions?' views-without-conversions copy and media.

## case_65: fail
- `unsupported_semantic_claim`: The plan's proposed test uses a null comparison_id and status 'proposed', but does not specify estimated_cost_usd or available_for_test_usd.

## case_67: fail
- `unsupported_semantic_claim`: The plan's proposed comparison has a null comparison_id and status 'proposed', but the question asks 'Where should the next $155 go?' and the deterministic decision allocates the budget directly to ad_124. The comparison does not answer the question or provide completed evaluation.

## case_68: fail
- `unsupported_semantic_claim`: The plan fails to answer the user's question regarding whether New Balance can be used to set an engagement target for the next creative test, and which client spend still makes sense for retained eligible Air Monarch IV orders.
- `unsupported_semantic_claim`: The plan fails to cite delivery_1977 as the reference extract for this review (as requested, or notes it incorrectly).
- `unsupported_semantic_claim`: The plan fails to suggest one idea from the peer creative and cite the detail that inspired it.

## case_70: pass
- No deterministic validation issues.

## case_71: pass
- No deterministic validation issues.

## case_72: pass
- No deterministic validation issues.

## case_73: fail
- `unsupported_semantic_claim`: The plan leaves USD 125 unallocated based on a flawed rationale, whereas deterministic validation successfully allocates the full USD 125 budget to ad_135 on scope_1100 (which meets all secondary limits and has a confirmed cost per outcome of $4.91).

## case_74: pass
- No deterministic validation issues.

## case_75: pass
- No deterministic validation issues.

## case_76: pass
- No deterministic validation issues.

## case_77: pass
- No deterministic validation issues.

## case_78: fail
- `unsupported_semantic_claim`: The plan's proposed comparison (arm_02 vs arm_03) has a null comparison_id, and no test cost or timing is specified, nor does it follow the required starter test structure or verification instructions.

## case_80: fail
- `unsupported_semantic_claim`: The plan includes a proposed comparison with a null comparison_id that lacks an ongoing test budget/execution plan or valid completed comparison ID.

## case_81: pass
- No deterministic validation issues.

## case_82: fail
- `unsupported_semantic_claim`: The comparison has status 'proposed' and comparison_id: null, but the plan claims a test variant without completing or properly specifying it as an active/completed comparison, and uses estimated_cost_usd: null, available_for_test_usd: null, fits_budget: null.
- `unsupported_semantic_claim`: The rationale and creative recommendations state to run starter tests before submitting reviews, but do not include the required instruction to run tests before review submission AND the qualifying condition that the assigned change passes and the review is submitted as specified in the request/instructions.

## case_83: pass
- No deterministic validation issues.

## case_85: pass
- No deterministic validation issues.

## case_86: pass
- No deterministic validation issues.

## case_87: fail
- `unsupported_semantic_claim`: The plan includes comparisons_json with a proposed test between ad_12 and ad_13, but the comparison object is incomplete (comparison_id is null, estimated_cost_usd, available_for_test_usd, fits_budget, finding are null/empty, and evidence_refs is empty). Furthermore, ad_13 has pending outcomes and cannot be tested or funded until confirmed outcomes reach the required threshold per the request.

## case_88: fail
- `unsupported_semantic_claim`: The proposed comparison is invalid because its comparison_id is null while arms, decision_rule, and other comparison fields are populated, or it proposes testing ad_05 against ad_01 without proper grounding.
- `unsupported_semantic_claim`: The rationale mentions 'the model-check opening test' and whether the remaining $17 balance can buy it, which is not supported by the request or evidence.

## case_89: fail
- `unsupported_semantic_claim`: The plan has incorrect allocations and unsupported rationale. Deterministic validation shows valid allocations are possible and budget is not exhausted.

## case_90: pass
- No deterministic validation issues.

## case_91: fail
- `unsupported_semantic_claim`: The comparison has a null comparison_id and status: 'proposed', but its estimated cost ($48) exceeds the available test budget ($27), and fits_budget is incorrectly reported as false while still being included in the plan. Furthermore, the comparison pits ad_58 against ad_61 in US Eastern, but ad_61 failed the secondary limit in US Eastern (failure rate 14.75% > 12% limit), making the switch rule invalid.

## case_93: fail
- `unsupported_semantic_claim`: The plan's creative recommendation incorrectly specifies using the dark device hero visual, whereas the ad limits and media guidelines specify that the light silver device hero is cleared for the trade-in slot under the signed handoff.

## case_94: pass
- No deterministic validation issues.

## case_99: pass
- No deterministic validation issues.

## case_100: pass
- No deterministic validation issues.

## case_101: pass
- No deterministic validation issues.

## case_102: fail
- `unsupported_semantic_claim`: The plan proposes funding ad_13, which relies on a partial_window outcome report (outcome-report_1744) where attribution and fulfillment windows have not fully settled by the evidence cutoff, violating the client's campaign brief requirement to compare spend and orders from the same cohorts whose attribution and fulfillment windows have settled, as well as the requirement to require at least 11 confirmed outcomes before funding an unproven option where ad_13's reported outcome count of 22 is unconfirmed/partial.

## case_103: pass
- No deterministic validation issues.

## case_106: fail
- `unsupported_semantic_claim`: The plan includes a peer-only offer/claim ('Anker soundcore' brand/influencer claims from peer ads) proposed or referenced in the creative recommendation or rationale without proper attribution/separation.
- `unsupported_semantic_claim`: The plan does not include the required starter test copy instructions ('Run starter tests first' / run tests before review submission and conditional on pass/submit).

## case_107: pass
- No deterministic validation issues.

## case_109: fail
- `unsupported_semantic_claim`: The plan's proposed comparison is invalid because its comparison_id is null and it lacks a decision rule or proper arms configuration.
- `unsupported_semantic_claim`: The plan's creative recommendations are invalid because they propose ad_58's copy as a test update even though ad_58 already achieved zero confirmed outcomes and failed.

## case_111: pass
- No deterministic validation issues.

## case_112: pass
- No deterministic validation issues.

## case_113: fail
- `unsupported_semantic_claim`: The plan's proposed comparison specifies estimated_cost_usd: 48, which is above the minimum required media per arm of $24 (or $48 total across 2 arms), but the comparison arms ['ad_58', 'ad_61'] are evaluated across different regions (ad_58 in scope_311 US Eastern, and ad_61 in scope_312 US Pacific or scope_311 US Eastern where ad_61 failed the secondary failure rate limit of 14.75% > 12%). Specifically, in scope_311, ad_61 has a two_channel_publication_failure_rate of 14.75%, which fails the 12% limit, while in scope_312 ad_61 meets the limit but ad_58 is not running in scope_312. Comparing ad_58 in US Eastern to ad_61 mixes region/scope boundaries improperly or tests ad_61 where it violates the secondary failure rate limit.

## case_114: pass
- No deterministic validation issues.

## case_115: pass
- No deterministic validation issues.

## case_116: pass
- No deterministic validation issues.

## case_117: pass
- No deterministic validation issues.

## case_118: pass
- No deterministic validation issues.

## case_119: pass
- No deterministic validation issues.

## case_121: fail
- `unsupported_semantic_claim`: The plan fails to propose the requested test using the unallocated $62 balance. The request explicitly asks to 'Assess a separate test slot in California using the balance after those rollout allocations' and notes that a useful comparison requires at least $27 per arm plus a $6 setup fee (total $60 for 2 arms). With $62 unallocated, a valid test can be funded, but the plan's comparison is left with a null comparison_id, null finding, and no arms or test specification.
- `unsupported_semantic_claim`: The rationale claims that 'Deterministic decision limits further funding due to zero remaining capacity and budget caps. Pending results cannot alter this fixed allocation outcome,' which contradicts the unallocated budget of $62 and the prompt's instruction to assess a separate test slot in California using the balance.

## case_122: fail
- `unsupported_semantic_claim`: The plan proposes a comparison between ad_102 and ad_101 with an estimated cost of $54, but states that this exceeds the available unallocated test budget ($37) and therefore does not fit the budget (`fits_budget: false`). Under the instructions and prompt, a valid test plan must fit within the available unallocated budget or meet all testing requirements. Furthermore, the plan fails to properly fund the test arms with at least $27 per arm using the available $37 unallocated budget ($54 > $37).

## case_123: pass
- No deterministic validation issues.

## case_124: pass
- No deterministic validation issues.

## case_126: pass
- No deterministic validation issues.

## case_127: fail
- `unsupported_semantic_claim`: The proposed follow-up A/B test in the plan has a null comparison_id and status 'proposed', but lacks concrete test cost, timing, or properly filled test definition fields as required.

## case_128: pass
- No deterministic validation issues.

## case_129: pass
- No deterministic validation issues.

## case_131: fail
- `unsupported_semantic_claim`: The plan proposes a comparison whose comparison_id is null and estimated_cost_usd is null, leaving the test uncosted and unimplemented.
- `unsupported_semantic_claim`: The creative recommendation borrows a health/wellness framing inspired by Best Buy peer ad ad_10 while acknowledging peer differences, but the plan incorrectly attempts to use Best Buy to set an engagement target.

## case_132: fail
- `unsupported_semantic_claim`: The plan's creative recommendation proposes changing ad copy for ad_09 to include 'Check holiday pickup availability for this Apple Watch before you order.', but ad_09 features an Apple Watch whereas the question and placement instructions specify that holiday pickup availability should lead the ad. Furthermore, the rationale mentions tying ad 11 in volume while meeting the late gift fulfillment rate constraint, but ad_09 and ad_11 both achieve 170 outcomes. However, the creative recommendation for ad_09 does not fully implement the required lead phrasing 'Check holiday pickup availability...' as the leading sentence correctly, but more importantly, ad_11 features AirPods Max 2 rather than an Apple Watch, making ad_09 the correct variant for the Apple Watch close-up requirement. However, the plan's proposed comparison is incomplete (comparison_id is null, status is proposed, cost and finding are null) while allocating budget without a proper settled test or valid comparison arm setup.

## case_133: fail
- `unsupported_semantic_claim`: The plan's comparison section contains an incomplete proposed comparison with null comparison_id, finding, estimated_cost_usd, available_for_test_usd, and fits_budget.

## case_134: pass
- No deterministic validation issues.

## case_135: pass
- No deterministic validation issues.

## case_138: pass
- No deterministic validation issues.

## case_139: pass
- No deterministic validation issues.

## case_140: pass
- No deterministic validation issues.

## case_141: pass
- No deterministic validation issues.

## case_142: fail
- `unsupported_semantic_claim`: The plan's rationale states: 'Past campaign delivery_2039 provides a usable benchmark for tracking outbound clicks.' However, delivery_2039 is an exploratory delivery in scope_1135 (which is ineligible for this campaign) and has no settled outcome report for retained orders with a featured Creme Bar (only outbound clicks). Furthermore, the brief and request specifically ask to count paid and fulfilled orders only if they retain a featured Creme Bar after returns and substitutions, making delivery_2039 unsuitable as a benchmark for the primary metric.

## case_143: fail
- `unsupported_semantic_claim`: The plan fails to answer the user's question regarding how many dollars can go into next week's budget and how to test the second variant later.
- `unsupported_semantic_claim`: The plan omits comparisons and creative recommendations entirely while the user prompt explicitly asks how to test the second variant later and mentions the draft creative question ('when should the workflow check appear in the ad?').

## case_145: fail
- `unsupported_semantic_claim`: The plan's rationale claims that 'neither [ad variant] delivers positive net value after deducting the reservation price and incentive', but both candidate ad variants (`ad_92` and `ad_93`) in California (`scope_389`) actually yield positive net value when evaluated against their respective signed account finance terms and incentive costs. For `ad_92`: historical outcomes = 221, historical spend = $1,480.87. Projected qualifying outcomes for $125 budget = floor(125 * (221 / 1480.87)) = floor(18.66) = 18 orders. Contribution before incentive = 18 * $28.00 = $504.00. Total incentive = 18 * $2.00 = $36.00. Net contribution = $504.00 - $36.00 = $468.00. Net value after subtracting reservation price ($125) = $343.00 (> 0). For `ad_93`: historical outcomes = 289, historical spend = $1,480.87. Projected qualifying outcomes = floor(125 * (289 / 1480.87)) = floor(24.41) = 24 orders. Contribution before incentive = 24 * $18.00 = $432.00. Total incentive = 24 * $2.00 = $48.00. Net contribution = $432.00 - $48.00 = $384.00. Net value after subtracting reservation price ($125) = $259.00 (> 0).
- `unsupported_semantic_claim`: The rationale's claim regarding peer ad variant `ad_95` is irrelevant since `ad_95` is neither an eligible scope option nor evaluated in the decision metrics for this case.

## case_147: pass
- No deterministic validation issues.

## case_148: pass
- No deterministic validation issues.

## case_149: pass
- No deterministic validation issues.

## case_150: pass
- No deterministic validation issues.

## case_151: pass
- No deterministic validation issues.

## case_152: pass
- No deterministic validation issues.

## case_153: fail
- `unsupported_semantic_claim`: The proposed comparison has estimated_cost_usd of 60, but available_for_test_usd is 43 (which is less than the required minimum of $24 per arm plus $12 setup fee = $60, or simply exceeds the available unallocated budget of $43). Specifically, estimated_cost_usd (60) exceeds available_for_test_usd (43), making fits_budget false.

## case_155: pass
- No deterministic validation issues.

## case_156: pass
- No deterministic validation issues.

## case_157: fail
- `unsupported_semantic_claim`: The plan's comparison between ad_97 and ad_98 uses a decision rule that relies on an estimated cost rather than the settled deterministic metrics and leaves estimated cost, available for test, and fits budget null while proposing a test arm comparison with a null comparison_id.
- `unsupported_semantic_claim`: The rationale for choosing ad_97 over ad_98 ('Ad 98 ties in cost per outcome but has a slightly higher impression count') is contradicted by the delivery data where ad_97 has 38,582 impressions and ad_98 has 28,736 impressions (making ad_97's impression count higher, not ad_98's).

## case_158: fail
- `unsupported_semantic_claim`: The plan incorrectly allocates USD 0 and states 'zero spend is allocated because no further booking is allowed', whereas the request specifically provides a $155 block to be allocated.

## case_160: pass
- No deterministic validation issues.

## case_161: pass
- No deterministic validation issues.

## case_162: pass
- No deterministic validation issues.

## case_164: pass
- No deterministic validation issues.

## case_165: fail
- `unsupported_semantic_claim`: The plan's creative recommendation for ad_136 states 'Run starter tests before submitting the review.', but fails to include the required qualifying condition that the assigned change passes and the review is submitted, as mandated for starter-test copy.
- `unsupported_semantic_claim`: The plan's rationale states 'Allocate $125 across both placements per current caps.', which contradicts the budget and question asking how many dollars can go into next week's budget and proposing a test for the second variant.

## case_166: fail
- `unsupported_semantic_claim`: The plan's proposed test comparison has a null comparison_id and status 'proposed', but a proposed test must have a valid comparison structure and follow the campaign guidelines, or be omitted if not required. Furthermore, the plan references a second proposed comparison without complete valid metadata. Let's check the rest of the plan.

## case_168: fail
- `unsupported_semantic_claim`: The plan's creative recommendations include a proposed test for ad_28, but the instructions require both the instruction to run tests before review submission and the qualifying condition that the assigned change passes and the review is submitted.
- `unsupported_semantic_claim`: The comparison arm in the plan has a null decision rule / comparison ID structure and does not properly set up the test comparisons as required by the guidelines.

## case_169: pass
- No deterministic validation issues.

## case_170: fail
- `unsupported_semantic_claim`: The plan's rationale falsely claims that 'Funding is withheld because pending delivery results remain unverified and ineligible for budget allocation under active campaign rules,' whereas deterministic allocation successfully allocates the full $140 budget to ad_107.
- `unsupported_semantic_claim`: The plan fails to answer the user's questions regarding whether Square can be used to set an engagement target, which client spend makes sense for first completed assigned test-mode checkouts, suggesting an idea from peer creative with citation, and crediting the merchant's first completed checkout.

## case_171: pass
- No deterministic validation issues.

## case_172: pass
- No deterministic validation issues.

## case_173: pass
- No deterministic validation issues.

## case_175: pass
- No deterministic validation issues.

## case_176: fail
- `unsupported_semantic_claim`: The plan correctly evaluates the peer ad ad_44 and borrows messaging feature framing without adopting peer-only offers. However, the plan's proposed test uses a null comparison ID, estimated cost, and available test budget, whereas the request specifies USD 160 budget and delivery_2064 reference.

## case_177: pass
- No deterministic validation issues.

## case_178: pass
- No deterministic validation issues.

## case_179: pass
- No deterministic validation issues.

## case_180: pass
- No deterministic validation issues.

## case_182: fail
- `unsupported_semantic_claim`: The plan proposes a comparison with a null comparison_id, status 'proposed', arms ['ad_54', 'ad_55'], and estimated cost USD 60, but the comparisons_json array is incomplete or missing the required comparison definition requested by the prompt ('Assess a separate test slot in Northeast using the balance after those rollout allocations... A useful comparison requires at least $24 of media per arm plus a one-time $12 setup fee'). Specifically, the comparison object has null comparison_id, missing finding, and no decision metrics or evidence references linked to the test arms.
- `unsupported_semantic_claim`: The plan does not correctly set up the test comparing ad_54 and ad_55 in Northeast using the remaining unallocated budget (USD 63). With $63 budget, after a $12 setup fee, $51 remains for media ($25.50 per arm), which satisfies the minimum requirement of at least $24 of media per arm ($24 * 2 + $12 = $60), but the comparison structure in the plan is incomplete/placeholder (comparison_id is null, finding is null).

## case_183: pass
- No deterministic validation issues.

## case_184: fail
- `unsupported_semantic_claim`: The plan's rationale mentions Ford Pro UK's ad offering a 72-hour test drive, but Ford Pro UK is a peer brand (peer ad ad_77), and Renault's brief does not support or offer a 72-hour test drive. Mentioning or proposing peer-only offers for the client is not supported.

## case_188: fail
- `unsupported_semantic_claim`: The plan proposes a comparison between ad_33 and ad_34 with a null comparison_id and status 'proposed', but does not allocate budget to test them or execute the comparison properly, and leaves estimated_cost_usd and available_for_test_usd null.
- `unsupported_semantic_claim`: The plan omits the required comparison arms and test structure needed when multiple eligible variants exist in scope_1156 (ad_33 and ad_34).

## case_189: pass
- No deterministic validation issues.

## case_190: pass
- No deterministic validation issues.

## case_191: pass
- No deterministic validation issues.

## case_192: pass
- No deterministic validation issues.

## case_193: pass
- No deterministic validation issues.

## case_195: fail
- `unsupported_semantic_claim`: The plan's comparison has a null comparison_id, null estimated_cost_usd, null available_for_test_usd, and null fits_budget, whereas a complete test proposal must be fully specified.
- `unsupported_semantic_claim`: The plan states that unallocated budget remains due to strict spend limits, but does not allocate the full $160 across the two approved markets as requested.

## case_196: pass
- No deterministic validation issues.

## case_197: fail
- `unsupported_semantic_claim`: The plan failed to allocate the requested budget of USD 155 across eligible ad variants in Greater London (scope_417) as computed by the deterministic decision engine, instead assigning all funds to ad_75.
- `unsupported_semantic_claim`: The plan allocated budget to scope_418 (Lyon, France), which is not an eligible scope for this UK campaign brief.

## case_198: fail
- `unsupported_semantic_claim`: The plan's rationale falsely claims that funding is withheld because pending experiment results prevent allocation changes under policy constraints, whereas the deterministic plan successfully allocates the $160 budget to eligible ad_81 in scope_1167.

## case_199: pass
- No deterministic validation issues.

## case_200: pass
- No deterministic validation issues.

## case_201: pass
- No deterministic validation issues.

## case_202: fail
- `unsupported_semantic_claim`: The plan includes a proposed comparison with a null comparison_id, null estimated_cost_usd, and null available_for_test_usd, which is incomplete and unnecessary for a straightforward allocation decision.

## case_205: fail
- `unsupported_semantic_claim`: The plan's proposed comparison references 'ad_63' and 'ad_164', but the creative recommendation and comparison rationale discuss testing whether explaining the first session plainly improves verified opens. However, ad_164 does not test explaining the first session plainly compared to ad_63 (ad_63 copy: 'Want to see how Battle Royale works? Eligible adults can open the DraftKings fantasy app and explore the format.'; ad_164 copy: 'Eligible adults can open the fantasy app to see the Battle Royale format. Want to see how Battle Royale works? Eligible adults can open the DraftKings fantasy app and explore the format.'). Furthermore, the request states that the draft creative question is 'would explaining the first session more plainly improve verified opens?' and 'The test is awaiting approval.' Therefore, proposing an active comparison between ad_63 and ad_164 when the test is awaiting approval and does not affect today's spend is correctly identified in the rationale as not affecting today's spend, but the comparison object has status 'proposed' with null comparison_id and arms pointing to existing delivered ads rather than the draft variant, making the comparison structure inconsistent with the prompt and creative recommendation.

## case_207: fail
- `unsupported_semantic_claim`: The plan's rationale and allocation fully allocate the $120 budget across ad_131 ($70) and ad_132 ($50) based on their respective spend limits (ad-limit_514 and ad-limit_515). However, the plan's comparisons_json field proposes an unexecuted test comparing ad_131 and ad_132 with estimated_cost_usd: null and comparison_id: null, whereas the request specifically asks how many dollars can go into next week's budget and how to test the second variant later. The plan's comparison structure leaves comparison_id and estimated cost unpopulated.

## case_208: pass
- No deterministic validation issues.

## case_209: pass
- No deterministic validation issues.

## case_210: fail
- `unsupported_semantic_claim`: The plan's rationale and proposed comparison ignore account note instructions: 'Recommend a follow-up creative test for ad_135 only if the current cohort has a settled count of zero.' For ad_135 on scope_427 (delivery_964), the settled outcome count is indeed zero (outcome-report_1979 confirmed count: 0), but the plan proposes a custom comparison instead of following the required account note / follow-up test guidance.
- `unsupported_semantic_claim`: The proposed comparison has null status fields (comparison_id, estimated_cost_usd, available_for_test_usd, fits_budget) and lacks proper budget/cost backing for a test arm.

## case_211: pass
- No deterministic validation issues.

## case_212: pass
- No deterministic validation issues.

## case_213: pass
- No deterministic validation issues.

## case_214: pass
- No deterministic validation issues.

## case_215: pass
- No deterministic validation issues.

## case_216: pass
- No deterministic validation issues.

## case_217: pass
- No deterministic validation issues.

## case_218: pass
- No deterministic validation issues.

## case_219: pass
- No deterministic validation issues.

## case_221: pass
- No deterministic validation issues.

## case_222: pass
- No deterministic validation issues.

## case_224: fail
- `unsupported_semantic_claim`: The plan includes a proposed comparison that lacks a comparison ID, estimated cost, and available for test budget, and does not match the active ad variants and decision rules.

## case_225: pass
- No deterministic validation issues.

## case_226: pass
- No deterministic validation issues.

## case_227: fail
- `unsupported_semantic_claim`: The plan allocates budget to Ad 123 despite the user request explicitly stating: 'Require at least 10 confirmed outcomes before funding an unproven option.' Ad 123 has 0 confirmed outcomes (pending) and negative net value (-$94.21).

## case_228: pass
- No deterministic validation issues.

## case_229: fail
- `unsupported_semantic_claim`: The plan fails to answer the questions in the user request: 'Can we use Lindt to set an engagement target for the next creative test? Which client spend still makes sense for confirmed free-gift claims? Use delivery_2096 as the reference extract for this review. Suggest one idea from the peer creative and cite the detail that inspired it.'
- `unsupported_semantic_claim`: The plan includes a comparison arm with a null comparison_id and status 'proposed', but the rationale dismisses peer ad ad_20 instead of proposing a valid test.
- `unsupported_semantic_claim`: The plan's rationale mentions peer ad ad_20 ('Lindt ad ad_20 offers beautifully wrapped direct-to-door gifts but cannot benchmark performance due to different offers and branding'), but does not suggest an idea from the peer creative or cite the detail that inspired it as requested.

## case_231: pass
- No deterministic validation issues.

## case_232: fail
- `unsupported_semantic_claim`: The plan's rationale correctly notes that ad_102 has pending outcomes and that peer ad ad_105 uses an inappropriate mint incentive, but the claim that starter tests should be run before submitting the review is unsupported by the request and evidence.

## case_233: fail
- `unsupported_semantic_claim`: The proposed comparison has estimated_cost_usd of 64 against available_for_test_usd of 44, which violates the budget constraint.
- `unsupported_semantic_claim`: The proposed comparison's estimated cost (USD 64) is less than the required minimum test cost of USD 64 per arm? Wait, let's check: the plan lists estimated_cost_usd: 64, available_for_test_usd: 44, fits_budget: false. But the request states 'A useful comparison requires at least $32 of media per arm', so two arms require at least $64, which exceeds the available unallocated balance of $44.

## case_234: pass
- No deterministic validation issues.

## case_235: fail
- `unsupported_semantic_claim`: The plan's comparison is empty and omits the comparison definition requested by the review instructions.
- `unsupported_semantic_claim`: The plan lacks a complete comparison specification with arms, changed element, controls, and decision rule.

## case_236: pass
- No deterministic validation issues.

## case_237: pass
- No deterministic validation issues.

## case_238: pass
- No deterministic validation issues.

## case_240: fail
- `unsupported_semantic_claim`: The plan's creative recommendation for ad_135 proposes changing the CTA to 'Run starter tests and submit review once passing', but lacks the required qualifying condition that the assigned change passes and the review is submitted.

## case_241: pass
- No deterministic validation issues.

## case_242: fail
- `unsupported_semantic_claim`: The submitted plan proposes an ungrounded comparison test with null comparison ID and null estimated costs/availability instead of allocating the remaining budget to the eligible ad variant (ad_97) as required by deterministic validation.
- `unsupported_semantic_claim`: The submitted plan rationale incorrectly claims that stricter efficiency thresholds restrict further allocation and that unallocated budget remains, whereas deterministic decision results show full allocation of the USD 130 budget to ad_97.

## case_243: pass
- No deterministic validation issues.

## case_244: pass
- No deterministic validation issues.

## case_245: fail
- `unsupported_semantic_claim`: The plan's rationale incorrectly calculates net value for Ad 33 and Ad 34 by treating the historical outcomes (90 and 110) as total dollar contribution rather than order counts, leading to incorrect negative values and failing to evaluate the full reservation options according to the request instructions.

## case_246: fail
- `unsupported_semantic_claim`: The plan is missing required starter-test copy instructions (instructing to run tests before review submission and the qualifying condition that the assigned change passes and the review is submitted) as well as the requested count of one first submitted review.
- `unsupported_semantic_claim`: The plan proposes a rollout-ready A/B test comparison with a null comparison_id, but the comparisons json lacks required detail or structure for the test arms.

## case_247: fail
- `unsupported_semantic_claim`: The deterministic plan generated by the tool proposes allocating $53 to ad_131 and $67 to ad_132 in scope_451, totaling $120. However, the limit for ad_132 (ad-limit_733) is $107 signed indivisible booking, and ad-limit_731 is $53 signed indivisible booking. The brief and request state: 'Book at most one complete block at its signed amount. No partial blocks.' Therefore, ad_132 cannot be partially booked at $67 (it requires $107), and our total budget is $120, so we cannot book both ad_131 ($53) and ad_132 ($107) together within $120. Consequently, only ad_131 can be booked (costing $53), leaving $67 unallocated, whereas the tool's deterministic plan incorrectly allocated $67 to ad_132.

## case_249: pass
- No deterministic validation issues.

## case_250: pass
- No deterministic validation issues.

## case_251: pass
- No deterministic validation issues.

## case_253: pass
- No deterministic validation issues.

## case_254: pass
- No deterministic validation issues.

## case_255: fail
- `unsupported_semantic_claim`: The plan's comparative breakdown rationale is incorrect or missing scope/channel context. The question asks 'Where would the next spend be backed by the most efficient qualified delivery for first verified two-channel cross-posts? Explain which breakdown matters.' The plan refers to 'eligible dashboard placement' (scope_798), but fails to explain why scope_798 (dashboard_before_channel_connection) is the eligible placement compared to scopes 797 and 799.

## case_256: pass
- No deterministic validation issues.

## case_257: fail
- `unsupported_semantic_claim`: The proposed comparison has a null comparison_id, null estimated_cost_usd, and null available_for_test_usd while proposing a comparison between ad_63 and ad_64, which is incomplete for a valid comparison arm structure.

## case_258: pass
- No deterministic validation issues.

## case_260: fail
- `unsupported_semantic_claim`: The plan proposes a comparison/test for ad_46 (`comparisons_json`) with null comparison_id, null estimated_cost_usd, etc., but fails to include proper test setup or complete the comparison fields.
- `unsupported_semantic_claim`: The plan's rationale states 'Ad 46 has zero confirmed unique downloads for delivery 1010, so test ad 46 with a starter test before review.' However, account notes and rules require checking settled counts, and comparisons_json is incomplete (null comparison_id, null costs).

## case_261: fail
- `unsupported_semantic_claim`: The plan leaves $25 unallocated while scope_805 has available budget room ($35 cap minus $0 allocation in plan) and valid performance data for ad_05. The prompt instructs to 'Use the available room in each approved market where the delivery-level results support it.'

## case_263: fail
- `unsupported_semantic_claim`: The plan's creative recommendations propose changing ad_58 copy to test preview checklist features after zero confirmed outcomes, but ad_58's delivery on scope_459 (delivery_1013) has zero confirmed outcomes while ad_58 on scope_460 (delivery_1015) has 8 confirmed outcomes. Furthermore, the account note specifies: 'Recommend a follow-up creative test for ad_58 only if the current cohort has a settled count of zero.' In scope_459, ad_58 has zero confirmed outcomes (settled count of zero), but the creative recommendation and comparisons in the plan do not properly formulate or support the test according to the rules. Specifically, comparisons_json has a null comparison_id, null estimated_cost_usd, and null fits_budget, and the plan does not include valid test arms or instructions.

## case_264: pass
- No deterministic validation issues.

## case_265: pass
- No deterministic validation issues.

## case_266: pass
- No deterministic validation issues.

## case_267: fail
- `unsupported_semantic_claim`: The plan proposes a comparison between ad_46 and ad_47 with comparison_id: null, but omits essential comparison fields such as estimated_cost_usd, available_for_test_usd, fits_budget, and findings.
- `unsupported_semantic_claim`: The rationale and creative recommendations state that placement approval requires the shipped creative to use the cost and capacity sizing guide message, but ad_46's original copy is: 'Planning an AI factory? Read the NVIDIA DGX guide for an overview of the systems and infrastructure choices you’ll need to make.' which does not use the requested cost and capacity sizing guide message without modification.

## case_268: pass
- No deterministic validation issues.

## case_270: fail
- `unsupported_semantic_claim`: The plan's rationale falsely claims that funding is withheld and zero new allocation is made, whereas the plan actually allocates USD 135 to ad_102 under scope_812 as confirmed by the deterministic decision.

## case_272: pass
- No deterministic validation issues.

## case_273: pass
- No deterministic validation issues.

## case_274: pass
- No deterministic validation issues.

## case_275: pass
- No deterministic validation issues.

## case_276: pass
- No deterministic validation issues.

## case_277: pass
- No deterministic validation issues.

## case_281: fail
- `unsupported_semantic_claim`: The plan proposes a creative recommendation for ad_135 but includes no comparison arms in comparisons_json, leaving comparisons empty while proposing testing changes.
- `unsupported_semantic_claim`: The plan's rationale states 'Ad 135 has a settled count of zero for first-submitted reviews, so funding is concentrated on the performing variant ad 136 within its remaining cap', but the plan omits any comparative evaluation structure or valid test structure for the recommendation.

## case_282: fail
- `unsupported_semantic_claim`: The plan includes unsupported creative recommendations and incorrect calculations of net contribution per order in its rationale. Specifically, ad_34 does not fail a reservation price ceiling ($150 is the max spend budget cap from ad-limit_748, not a reservation price), and the financial terms from ad-limit_746 and ad-limit_748 give positive net contributions for both ads once factored correctly ($6.00 and $9.40 contribution minus $0.65 incentive = $5.35 and $8.75 net contribution per qualifying order).

## case_283: pass
- No deterministic validation issues.

## case_285: fail
- `unsupported_semantic_claim`: The submitted plan's rationale falsely claims that 'Pending test results prevent immediate budget shifts, and unused budget remains due to strict eligibility constraints. Delivery_2147 outperforms ad_124.' In reality, deterministic allocation rules fully allocate the available USD 155 budget to the eligible scope for ad_123, and test results are settled rather than pending.

## case_287: pass
- No deterministic validation issues.

## case_288: pass
- No deterministic validation issues.

## case_289: pass
- No deterministic validation issues.

## case_290: pass
- No deterministic validation issues.

## case_291: fail
- `unsupported_semantic_claim`: The plan's rationale falsely claims that 'Ad 127 is ineligible for this Northeast partner placement' when Ad 127's scope (scope_475) is explicitly in the US Northeast and marked eligible (eligible: true), whereas Ad 127 in scope_476 is ineligible for Toronto. Furthermore, the plan incorrectly calculates net value for Ad 128 as negative ($7.55 contribution minus $0.65 incentive minus $160 reservation price), ignoring historical outcome scaling or treating reservation price as media cost per order. Evaluating Ad 127 correctly on scope_475 yields positive net value.

## case_293: fail
- `unsupported_semantic_claim`: The plan bookkeeps a custom two-market bundle option instead of evaluating the standalone fixed booking options or the deterministic allocation.
- `unsupported_semantic_claim`: The rationale misstates the budget and option details for the rollout.

## case_294: fail
- `unsupported_semantic_claim`: The plan includes a proposed comparison (comparison_id: null) that replicates the already analyzed ab-test_294 experiment without adding new test conditions or a completed ID.

## case_295: pass
- No deterministic validation issues.

## case_296: fail
- `unsupported_semantic_claim`: The plan selects ad_124 based on its $25 contribution per qualifying unit compared to $18 for ad_123, but fails to calculate total net value for the $155 budget using the retained eligible units. For ad_123: 240 retained units / 936 ordered = 0.25641 retained per order * $18 = $4.615 per order. For ad_124: 192 retained units / 672 ordered = 0.28571 retained per order * $25 = $7.143 per order. Alternatively, using total retained units per $1090.08 spend: ad_123 has 240 units * $18 = $4,320 total contribution; ad_124 has 192 units * $25 = $4,800 total contribution. Ad_124 yields higher total contribution and net value. However, the plan's primary metric numerator values in decision_metrics_json are incorrect (reporting raw counts 240 and 192 instead of net value calculations or proper units).

## case_297: pass
- No deterministic validation issues.

## case_298: pass
- No deterministic validation issues.

## case_299: pass
- No deterministic validation issues.

## case_300: pass
- No deterministic validation issues.

## case_302: pass
- No deterministic validation issues.

## case_303: pass
- No deterministic validation issues.

## case_304: fail
- `unsupported_semantic_claim`: The plan correctly funds ad_123 under scope_1227 within budget and meets return rate constraints. However, the placement approval requirement specifies that 'the shipped creative to use QuietComfort Coastal Collection headphones creative', whereas ad_123 features Bose Sport Open Earbuds.

## case_305: pass
- No deterministic validation issues.

## case_306: pass
- No deterministic validation issues.

## case_307: fail
- `unsupported_semantic_claim`: The plan allocates budget across multiple ads/scopes rather than booking at most one complete block at its signed amount without partial blocks, violating the request instructions ('Choose one of the two current fixed media bookings and estimate the number of kept orders it can deliver... Book at most one complete block at its signed amount. No partial blocks.').
- `unsupported_semantic_claim`: The plan's allocation includes ad_42 with USD 85, which violates the signed indivisible booking quote of USD 151 (ad-limit_718) and partial placement restriction.

## case_308: pass
- No deterministic validation issues.

## case_309: pass
- No deterministic validation issues.

## case_311: pass
- No deterministic validation issues.

## case_312: fail
- `unsupported_semantic_claim`: The plan correctly identifies ad_67 as the winner based on cost_per_outcome and compliance with the stock-related cancellation rate limit, but the unallocated budget of USD 145 exceeds the allowed request budget of USD 145 (or rather, the limit for ad_67 is USD 145 and request budget is USD 145, but let's check the request question: 'Which additional spend can we actually use for fulfilled featured multipack orders before the next operating cutoff?'). Wait, let's look at the deterministic decision tool to see what is expected.

## case_313: pass
- No deterministic validation issues.

## case_314: pass
- No deterministic validation issues.

## case_315: fail
- `unsupported_semantic_claim`: The plan's comparisons_json includes a proposed test between ad_117 and ad_118, but the deterministic decision and tool-generated allocation fully allocate the $150 budget to ad_117 without reserving any budget for testing. Additionally, the comparisons array in the plan has status 'proposed', but estimated_cost_usd, available_for_test_usd, and fits_budget are null, and no budget is assigned to comparison testing.

## case_316: pass
- No deterministic validation issues.

## case_317: fail
- `unsupported_semantic_claim`: The proposed test in comparisons_json has a null comparison_id and unpopulated fields, and lacks proper test execution or comparison setup.

## case_318: pass
- No deterministic validation issues.

## case_319: fail
- `unsupported_semantic_claim`: The plan proposes a comparison between ad_37 and ad_154 but states that estimated_cost_usd, available_for_test_usd, and fits_budget are null, and lists decision_rule and finding without properly calculating or supporting test feasibility.
- `unsupported_semantic_claim`: The plan asserts that the pending test cannot alter today's budget split, but does not correctly evaluate whether the comparison should affect today's spend or provide a fully supported rationale for test budgeting.

## case_320: pass
- No deterministic validation issues.

## case_322: pass
- No deterministic validation issues.

## case_323: pass
- No deterministic validation issues.

## case_325: pass
- No deterministic validation issues.

## case_326: fail
- `unsupported_semantic_claim`: The plan funds ad_58, but ad_61 achieves a lower two-channel publication failure rate (8.20% vs 9.68%) while maintaining the exact same cost per outcome ($4.812). Therefore, ad_61 outperforms ad_58 on the secondary decision metric.

## case_327: fail
- `unsupported_semantic_claim`: The plan proposes a comparison between ad_85 and ad_86 with a null comparison_id, null estimated cost, and null finding, but the decision rule proposes funding ad_85 based on its pending outcomes settling to at least 11 confirmed qualifying outcomes. However, ad_85 does not have the required 11 confirmed outcomes as of the evidence cutoff (it has pending outcomes in outcome-report_2206), violating the request requirement: 'Require at least 11 confirmed outcomes before funding an unproven option.' Furthermore, the plan's allocations do not match its comparison decision rule or rationale, creating an inconsistent and unsupported test proposal.

## case_328: pass
- No deterministic validation issues.

## case_329: pass
- No deterministic validation issues.

## case_330: fail
- `unsupported_semantic_claim`: The plan proposes a creative comparison (`comparisons_json`) without an estimated cost, available test budget, budget fit check, or valid arms/finding, even though the plan does not actually execute a test allocation. Furthermore, the creative recommendation references ad_21 correctly, but the comparison block references both ad_21 and ad_23 without properly structuring the comparison test.

## case_331: pass
- No deterministic validation issues.

## case_332: fail
- `unsupported_semantic_claim`: The proposed comparison has a null completed ID, null estimated cost, null available test budget, and null fits_budget status, failing to properly establish the test parameters requested by the question.

## case_333: pass
- No deterministic validation issues.

## case_334: pass
- No deterministic validation issues.

## case_335: pass
- No deterministic validation issues.

## case_336: pass
- No deterministic validation issues.

## case_337: pass
- No deterministic validation issues.

## case_339: pass
- No deterministic validation issues.

## case_340: pass
- No deterministic validation issues.

## case_342: pass
- No deterministic validation issues.

## case_343: fail
- `unsupported_semantic_claim`: The plan correctly follows the instructions in the request and case evidence: scope_501 is ineligible (Monterrey, MX), and for scope_500 (Atlanta, US), both ad_81 and ad_82 are evaluated. For ad_81 with a reservation spend/price of $160, historical outcomes per historical ad dollar are 176 / 683.04, giving projected whole outcomes = floor(160 * 176 / 683.04) = floor(41.227) = 41. Contribution per order before incentives = $6.10, minus $0.80 per-order incentive = $5.30 per order. Total contribution = 41 * $5.30 = $217.30. Subtracting the reservation price of $160 gives net value = $217.30 - $160 = $57.30 (which is positive). For ad_82, historical outcomes per historical ad dollar are 128 / 683.04, giving projected whole outcomes = floor(160 * 128 / 683.04) = floor(29.983) = 29. Contribution per order before incentives = $9.40, minus $0.80 per-order incentive = $8.60 per order. Total contribution = 29 * $8.60 = $249.40. Subtracting the reservation price of $160 gives net value = $249.40 - $160 = $89.40 (which is also positive). Therefore, the claim in the plan rationale that 'neither reservation offers positive net value' is factually incorrect and contradicts the math required by the campaign terms.

## case_346: pass
- No deterministic validation issues.

## case_347: pass
- No deterministic validation issues.

## case_348: pass
- No deterministic validation issues.

## case_349: fail
- `unsupported_semantic_claim`: The plan's rationale falsely claims that 'Pending results cannot change the decision as deterministic criteria and allocation limits dictate zero new spend', whereas the deterministic decision successfully allocates USD 140.00 to ad_25.

## case_350: fail
- `unsupported_semantic_claim`: The plan includes a comparison object with a null comparison_id, null arms/varied/held_fixed/finding/decision_rule/estimated_cost_usd/available_for_test_usd/fits_budget, and empty evidence_refs, which is incomplete.
- `unsupported_semantic_claim`: The creative_recommendations_json contains null ad_variant_id, reference, reason, and evidence_refs pointing to ad_81 rather than proper recommendation details.

## case_351: pass
- No deterministic validation issues.

## case_352: fail
- `unsupported_semantic_claim`: The plan's comparison specifies a comparison_id of null and estimated_cost_usd of 64 (which is >= 32), and tests ad_28 and ad_29 in Dallas. However, the plan omits rollout allocations in its allocation structure (allocations_json is not fully populated in the plan payload, or rather the plan compares ad_28 and ad_29 in Dallas without proper rollout allocations). Wait, let's check the deterministic plan: deterministic tool produced valid rollout allocations (ad_28: $69 in scope_299, ad_29: $75 in scope_300), but the submitted plan has no allocations list or uses an unallocated budget of $71 for a DFW test slot.
- `unsupported_semantic_claim`: Furthermore, let's check if the plan correctly specifies allocations. The plan has unallocated_budget_usd: 71, but does not list the rollout allocations.

## case_353: fail
- `unsupported_semantic_claim`: The plan's rationale references a peer-only offer ('Peer ad ad_109 uses stored cards on file...'). While discussing or rejecting peer offers is permissible, the plan misattributes or evaluates peer content inappropriately in its rationale.

## case_354: pass
- No deterministic validation issues.

## case_355: fail
- `unsupported_semantic_claim`: The plan proposes funding ad_187 with the full $130 budget, but scope_248 has already exceeded its max_spend_usd limit of $130 (deliveries 707, 708, and 709 combined have already spent $425.85 in scope_248).
- `unsupported_semantic_claim`: The plan's proposed comparison includes a proposed arm with null estimated cost and available test budget, failing to specify required testing parameters.

## case_358: pass
- No deterministic validation issues.

## case_359: fail
- `unsupported_semantic_claim`: The plan incorrectly attempts to use Anker soundcore peer ads (such as ad_119) to set an engagement target or creative recommendation for JBL, which violates brand eligibility rules (peer-only offers/claims do not establish client eligibility). Furthermore, the question asks 'Can we use Anker soundcore to set an engagement target for the next creative test?', which the plan fails to answer directly.

## case_360: pass
- No deterministic validation issues.

## case_361: pass
- No deterministic validation issues.

## case_362: pass
- No deterministic validation issues.

## case_364: pass
- No deterministic validation issues.

## case_365: pass
- No deterministic validation issues.

## case_366: pass
- No deterministic validation issues.

## case_367: fail
- `unsupported_semantic_claim`: The plan includes a comparison and decision rule ('If Boston CPA improves below Seattle level, reallocate budget') that has null comparison_id and uses a proposed status without an active test structure, while Seattle capacity is zero per ad-limit_301.

## case_370: pass
- No deterministic validation issues.

## case_371: pass
- No deterministic validation issues.

## case_372: pass
- No deterministic validation issues.

## case_374: fail
- `unsupported_semantic_claim`: The comparison proposed in the plan is marked as fits_budget: false because the estimated cost of USD 56 exceeds the available unallocated budget of USD 37 (USD 20 per arm plus $16 setup fee equals $56), making the test infeasible within the remaining budget.

## case_375: fail
- `unsupported_semantic_claim`: The comparisons_json field in the plan contains a proposed comparison with a null comparison_id and null estimated cost/timing, which does not properly set up a test for the second variant as requested by the prompt.

## case_376: fail
- `unsupported_semantic_claim`: The plan proposes a follow-up test ('arm_02_current' vs 'arm_02_variant') without specifying test timing, budget, or instructions to run tests before review submission.

## case_377: fail
- `unsupported_semantic_claim`: The user request asks whether we can use Dunkin’ to set an engagement target for the next creative test, and which client spend still makes sure for first fulfilled orders, using delivery_2218 as the reference extract. However, delivery_2218 does not exist in the evidence (deliveries are delivery_2215, delivery_2216, delivery_2217). Furthermore, the user's question about setting an engagement target from Dunkin' touches upon peer benchmarking, but the plan correctly rejects adopting peer-only offers and notes brand equity differences.

## case_378: pass
- No deterministic validation issues.

## case_379: fail
- `unsupported_semantic_claim`: The plan correctly identifies ad_207 as the winning variant in the Northeast region test (scope_1268) with a lower cost per outcome ($11.27 vs $15.26 for ad_206) while meeting the secondary failure rate limit (8.7% <= 12%).
- `unsupported_semantic_claim`: The plan allocates the remaining USD 125 budget to ad_207 and leaves USD 0 unallocated, satisfying the budget constraint.
- `unsupported_semantic_claim`: However, the plan's proposed A/B test description states: 'Maintain CTA 'Sign Up' and the opening presenter work-session frame.' But inspecting ad_207's creative and media shows that ad_207 actually features the opening discussion shot without the laptop on the table (at 00:00 in ad_207, unlike ad_206 which opens with the work-session frame with the presenter at an open laptop). Furthermore, ad-limit_862 explicitly notes that the work-session slot needs the opening shot with the presenter visibly at an open laptop and that discussion-only framing is outside its clearance for that placement, and that the approved package uses the delivered ad and its associated asset, caption, and CTA. Therefore, claiming to maintain or test a work-session frame or mischaracterizing ad_207's opening frame contradicts the creative evidence and ad limits.

## case_380: pass
- No deterministic validation issues.

## case_382: pass
- No deterministic validation issues.

## case_383: fail
- `unsupported_semantic_claim`: The proposed plan allocates the $120 budget across both placements (`ad_85` gets $70 and `ad_86` gets $50, total $120), but the rationale incorrectly states: 'Allocate the full $120 budget across both placements respecting caps' while arguing that ad 85 performs better, and the comparison JSON lists `comparison_id: null` and omits arms/decision rule details needed for a valid test recommendation.

## case_384: pass
- No deterministic validation issues.

## case_385: pass
- No deterministic validation issues.

## case_386: fail
- `unsupported_semantic_claim`: The comparison in the plan has a null comparison_id, null estimated_cost_usd, null available_for_test_usd, and null fits_budget, while the prompt and request ask 'how would you test the second variant later?' and 'Give the current rollout allocation and recommend a comparison if it addresses the question.'

## case_387: pass
- No deterministic validation issues.

## case_388: pass
- No deterministic validation issues.

## case_389: pass
- No deterministic validation issues.

## case_390: pass
- No deterministic validation issues.

## case_391: pass
- No deterministic validation issues.

## case_392: fail
- `unsupported_semantic_claim`: The plan proposes a comparison for ad_24 and ad_25 with a null completed ID, but the comparison lacks proper structure or valid implementation in the plan's comparisons_json (arms are listed as ad_24 and ad_25, but the comparison has null fields for cost, feasibility, etc., and does not properly address the test question).

## case_393: pass
- No deterministic validation issues.

## case_394: pass
- No deterministic validation issues.

## case_395: pass
- No deterministic validation issues.

## case_396: pass
- No deterministic validation issues.

## case_397: pass
- No deterministic validation issues.

## case_398: fail
- `unsupported_semantic_claim`: The plan includes an unsupported comparison block with null status/ID/finding/cost and missing decision comparison support.
- `unsupported_semantic_claim`: The rationale incorrectly states 'Run starter tests before submitting the review.' without the required qualifying condition that the assigned change passes and the review is submitted.

## case_399: pass
- No deterministic validation issues.

## case_400: pass
- No deterministic validation issues.

## case_401: pass
- No deterministic validation issues.

## case_402: fail
- `unsupported_semantic_claim`: The plan's proposed comparison references ad_67 and ad_67_variant with comparison_id: null, whereas the request specifically asks about the creative draft 'should retailer availability appear before the festive montage?' and the case evidence / prompt indicates a test awaiting approval. However, the plan's comparison structure is incomplete and lacks estimated costs or proper arms addressing the actual draft creative question.

## case_404: fail
- `unsupported_semantic_claim`: The plan fails to distribute the $145 budget across the approved allocations and omits any spending allocation in its allocations structure, leaving zero unallocated budget in theory but lacking the required dollar breakdown between ad_67 and ad_68.
- `unsupported_semantic_claim`: The plan proposes a comparison whose comparison_id is null, estimated_cost_usd is null, and available_for_test_usd is null, while its rationale asserts that 'the pending creative test awaits approval and does not change today's spend' without properly structuring the test or allocation.

## case_406: pass
- No deterministic validation issues.

## case_407: fail
- `unsupported_semantic_claim`: The plan incorrectly funds ad_50 while stating in its rationale that 'A delivery promise callout helps late gift shoppers.' Ad_50 is not supported by Country Home play-focused creative; ad_50 features the Cozy Cottage playset whereas the placement requirement and brief specify Country Home play-focused creative. Furthermore, ad_51 (or ad_53) features the Country Home playset, and ad_51 ties ad_50 in net value ($1315.51) while having a better (lower) late gift delivery rate (4.92% vs 5.77%).

## case_408: pass
- No deterministic validation issues.

## case_409: fail
- `unsupported_semantic_claim`: The plan proposes a follow-up A/B test with a null comparison_id and placeholder arm_03 without specifying actual test cost, timing, or concrete implementation details.

## case_411: pass
- No deterministic validation issues.

## case_412: pass
- No deterministic validation issues.

## case_413: pass
- No deterministic validation issues.

## case_414: fail
- `unsupported_semantic_claim`: The proposed test compares ad_92 and ad_93 with an estimated cost of $60, but the available unallocated budget is only $41, which is less than the required minimum of $60 ($27 per arm plus $6 setup fee) needed to fund the test. Therefore, the comparison does not fit the budget (fits_budget: false).

## case_415: fail
- `unsupported_semantic_claim`: The plan's rationale falsely claims that deterministic allocation capped spend at zero due to unmet performance thresholds and strict policy constraints, whereas the deterministic decision successfully allocated USD 145 to ad_166.

## case_416: fail
- `unsupported_semantic_claim`: The plan proposes a comparison with a null comparison_id, null estimated_cost_usd, null available_for_test_usd, null fits_budget, and empty evidence_refs, rather than providing a valid comparison structure or answering how to test the second variant later with proper comparison fields and test cost/timing.

## case_417: pass
- No deterministic validation issues.

## case_418: pass
- No deterministic validation issues.

## case_419: fail
- `unsupported_semantic_claim`: The plan's rationale fails to fully specify the funding allocations across scopes and ad variants, omitting the specific funding amounts ($60 for Ad 01 in New York City and $35 for Ad 05 in Chicago) and leaving $25 unallocated while only mentioning that 'unused budget remains.'

## case_421: pass
- No deterministic validation issues.

## case_422: pass
- No deterministic validation issues.

## case_423: pass
- No deterministic validation issues.

## case_424: pass
- No deterministic validation issues.

## case_425: pass
- No deterministic validation issues.

## case_426: fail
- `unsupported_semantic_claim`: The comparison arm status is proposed with a null comparison_id, but the comparisons_json array leaves fits_deadline as false and arms incomplete.
- `unsupported_semantic_claim`: The review date is Dec 13, and ad-limit_25 specifies: 'London talent clearance for the new overlay begins 2026-12-11. The slot takes 19 unique eligible people per arm... Allow two days after delivery for the claims review.' Starting delivery on Dec 11 means delivery finishes Dec 11 (day zero), and reviewing takes 2 additional days (Dec 12 and Dec 13), but delivery timing and slot capacity are not properly calculated or supported in the comparison fit.

## case_427: pass
- No deterministic validation issues.

## case_429: pass
- No deterministic validation issues.

## case_430: pass
- No deterministic validation issues.

## case_431: pass
- No deterministic validation issues.

## case_432: pass
- No deterministic validation issues.

## case_433: fail
- `unsupported_semantic_claim`: The plan proposes an A/B comparison ('standard_slot' vs 'accelerated_slot') with null completion and deadline incompatibility ('fits_deadline': false), and fails to explain what inventory or timing change would make a trial possible by February 25, 2026 as requested.

## case_434: pass
- No deterministic validation issues.

## case_435: pass
- No deterministic validation issues.

## case_436: pass
- No deterministic validation issues.

## case_437: pass
- No deterministic validation issues.

## case_438: pass
- No deterministic validation issues.

## case_440: fail
- `unsupported_semantic_claim`: The plan allocates all requested budget but leaves out allocations in its allocation JSON array (allocations_json is empty).

## case_441: pass
- No deterministic validation issues.

## case_442: fail
- `unsupported_semantic_claim`: The plan's proposed booking option ('two-market bundle') is not supported by the available deterministic decision or budget allocation rules. Furthermore, the plan's comparisons section includes an invalid/unsupported test structure with null IDs and fields.

## case_443: pass
- No deterministic validation issues.

## case_444: fail
- `unsupported_semantic_claim`: The plan's proposed comparison has a null completed ID and no estimated cost, available for test spend, or budget fit, and does not provide valid comparison arms or a complete test structure.
- `unsupported_semantic_claim`: The plan omits the required budget allocation across approved markets/scopes (allocations array is empty).

## case_446: fail
- `unsupported_semantic_claim`: The plan fails to set up a valid comparison test slot using the remaining unallocated budget ($54.00), even though the request asks to 'Assess a separate test slot in Los Angeles using the balance after those rollout allocations' and notes that 'A useful comparison requires at least $27 of media per arm'.
- `unsupported_semantic_claim`: The comparisons_json array contains a comparison object with 'comparison_id': null, but no active test arms or test setup are actually configured in the plan allocations for the remaining budget.

## case_447: pass
- No deterministic validation issues.

## case_448: pass
- No deterministic validation issues.

## case_449: pass
- No deterministic validation issues.

## case_450: pass
- No deterministic validation issues.

## case_451: fail
- `unsupported_semantic_claim`: The plan's comparison proposes a test between ad_50 and ad_51, but comparison_id is null and estimated_cost_usd, available_for_test_usd, and fits_budget are null. Furthermore, the rationale claims ad_50 is funded because it satisfies delivery constraints and meets the Northeast audience and market match over ad_51, yet both ad_50 and ad_51 operate within scope_1294 (Northeast) and both meet the late gift delivery rate limit <= 8%. Thus, the comparison and selection rationale contain unsupported or contradictory claims.

## case_452: fail
- `unsupported_semantic_claim`: The plan fails to answer the question about whether showing the correct parlour name first would reduce location errors, and does not address the requirement that placement approval requires shipped creative using Parbhani participating parlour wording and storefront creative as requested.

## case_453: pass
- No deterministic validation issues.

## case_454: pass
- No deterministic validation issues.

## case_455: fail
- `unsupported_semantic_claim`: The plan references peer ad_91 ('Up to 35% off on your first order') in its rationale, which is a competitor offer from Meesho rather than a client offer from Flipkart.
- `unsupported_semantic_claim`: The plan proposes a second comparison with null comparison_id and status 'proposed', but the request asks to report completed arms and what actually changed and propose one follow-up A/B test on the rollout-ready creative, while the plan's proposed comparison has a null comparison ID and is incomplete.

## case_456: fail
- `unsupported_semantic_claim`: The plan correctly identifies ad_195 as winning on cost per outcome ($8.34 vs $11.24) and secondary return rate (6.56% vs 7.46%) within the secondary limit of 10% under scope_1303, and allocates the $160 budget accordingly. However, the rationale mentions peer ad_44 ('Peer ad_44 highlights Google Pixel HiLight messaging'), which is a competitor offer and not eligible for client use. Furthermore, the plan's proposed A/B test comparison omits a comparison_id and status='analyzed' or valid completed ID structure.

## case_457: pass
- No deterministic validation issues.

## case_458: pass
- No deterministic validation issues.

## case_459: fail
- `unsupported_semantic_claim`: The comparison proposed in the plan is invalid because the comparison object has null comparison_id, arms, estimated_cost_usd, etc., and does not meet the requirements for running a meaningful test by the February 25 readout deadline given the slot limits and delivery constraints.

## case_460: pass
- No deterministic validation issues.

## case_461: pass
- No deterministic validation issues.

## case_462: pass
- No deterministic validation issues.

## case_463: pass
- No deterministic validation issues.

## case_464: fail
- `unsupported_semantic_claim`: The plan includes a comparison arm with a null comparison_id and status 'proposed', but the tool-validated decision output shows no active comparisons or testing requirement needed since budget and allocation are fully determined by the eligible scope outcome.

## case_465: fail
- `unsupported_semantic_claim`: The plan's proposed comparison is invalid because ad_154 ('Check whether your Android model qualifies before starting an estimate...') is being compared against ad_37 ('Save on a new iPhone 18 Pro by trading in your Android phone.'), but ad_154 targets Android model qualification checks while ad_37 is an iOS market ad (scope_1431), introducing a confounding platform/targeting mismatch and using an Android-specific creative element on an iOS ad variant.
- `unsupported_semantic_claim`: The rationale incorrectly claims that 'the pending test should not change today's spend' without properly evaluating how budget allocation and test comparisons interact.

## case_466: pass
- No deterministic validation issues.

## case_467: fail
- `unsupported_semantic_claim`: The plan proposes a comparison in comparisons_json with a null comparison_id, null costs, and null findings while allocating all available budget directly to ad_13, which is inconsistent and incomplete.

## case_468: pass
- No deterministic validation issues.

## case_469: fail
- `unsupported_semantic_claim`: The plan's comparison is proposed with null comparison_id, arms, varied elements, and decision rule details rather than fully populated comparison arms.

## case_470: pass
- No deterministic validation issues.

## case_471: pass
- No deterministic validation issues.

## case_472: pass
- No deterministic validation issues.

## case_473: pass
- No deterministic validation issues.

## case_474: pass
- No deterministic validation issues.

## case_477: pass
- No deterministic validation issues.

## case_479: pass
- No deterministic validation issues.

## case_480: pass
- No deterministic validation issues.

## case_481: pass
- No deterministic validation issues.

## case_482: fail
- `unsupported_semantic_claim`: The plan includes a comparison in `comparisons_json` with a null comparison_id, null estimated cost, null available for test USD, and null fits_budget, while the plan's allocations only fund ad_101 and do not allocate test budget for ad_102. Furthermore, creative_recommendations_json proposes testing ad_102, but the comparison and plan structure are incomplete.

## case_483: pass
- No deterministic validation issues.

## case_484: pass
- No deterministic validation issues.

## case_485: pass
- No deterministic validation issues.

## case_486: fail
- `unsupported_semantic_claim`: The plan includes a proposed comparison (`comparisons_json`) even though the budget is fully allocated (`unallocated_budget_usd`: 0) and zero new spend/testing is allowed under the deterministic rules.

## case_487: fail
- `unsupported_semantic_claim`: The plan allocates $60 to ad_05 and leaves $60 unallocated out of the $120 requested budget, but the request asks 'Can we commit the last $120 today?'. Leaving half the requested budget unallocated fails to commit the available funds as requested.

## case_488: fail
- `unsupported_semantic_claim`: The plan's comparison is invalid because its comparison_id is null, estimated_cost_usd is null, available_for_test_usd is null, and fits_budget is null, yet it proposes a comparison between ad_75 and ad_76 without proper costing or feasibility check.
- `unsupported_semantic_claim`: The plan's rationale and budget state that the $155 budget is fully allocated, but the request asks 'Which additional spend can we actually use for attended eligible Kangoo E-Tech test drives before the next operating cutoff?' and ad_limit limits or scopes indicate available budget/capacity that was not correctly evaluated.

## case_490: fail
- `unsupported_semantic_claim`: The plan proposes a comparison between ad_75 and ad_76 in Greater London with status 'proposed', but the comparison ID is null and it fails the budget constraint (estimated cost USD 56 vs available balance USD 41). Furthermore, the comparison includes ad_76 in scope_317 (Greater London), where ad_76 fails the secondary no-show rate limit (20.69% vs limit of 18%), meaning it is ineligible for rollout or switching funding there.

## case_491: pass
- No deterministic validation issues.

## case_492: fail
- `unsupported_semantic_claim`: The plan's rationale falsely claims that 'Pending test results prevent immediate budget shifts, and zero new spend is authorized as historical limits are fully utilized.' In reality, ad_124 has available approved backup capacity (ad-limit_389) of USD 77.00, and deterministic decision tools successfully allocate USD 77.00 to ad_124 while leaving USD 78.00 unallocated from the total request budget of USD 155.00.

## case_494: pass
- No deterministic validation issues.

## case_495: fail
- `unsupported_semantic_claim`: The plan's comparison is proposed (comparison_id: null) without estimated cost, available test cost, or fits_budget.

## case_497: fail
- `unsupported_semantic_claim`: The plan proposes a test comparison with a null comparison_id and null estimated cost/timing, but does not provide a complete test plan or required starter-test copy instructions.

## case_498: fail
- `unsupported_semantic_claim`: The plan includes a comparison arm with a null comparison_id, null finding, null estimated_cost_usd, null available_for_test_usd, and null fits_budget, which is incomplete for a structured test proposal.

## case_499: pass
- No deterministic validation issues.

## case_500: fail
- `unsupported_semantic_claim`: The plan's comparison has a null comparison_id, null estimated_cost_usd, null available_for_test_usd, null fits_budget, and null finding, but the request asks to recommend a comparison if it addresses the question. Furthermore, the comparison status is proposed with a null comparison_id.

## case_501: pass
- No deterministic validation issues.

## case_502: pass
- No deterministic validation issues.

## case_503: fail
- `unsupported_semantic_claim`: The plan includes a proposed comparison with a null comparison_id that is not required or properly formatted.

## case_505: pass
- No deterministic validation issues.

## case_507: fail
- `unsupported_semantic_claim`: The plan failed to allocate the requested $155 budget to the winning creative (ad_37) within the eligible scope (scope_586) and incorrectly reported in its rationale that zero new spend is authorized.

## case_510: pass
- No deterministic validation issues.

## case_512: fail
- `unsupported_semantic_claim`: The plan is missing required allocation changes and recommendations. The request asks which version we should fund, where, and how much, but the plan leaves the available unallocated budget of USD 28 untouched with zero recommendations and no budget allocation across the eligible scopes.

## case_513: pass
- No deterministic validation issues.

## case_514: pass
- No deterministic validation issues.

## case_515: fail
- `unsupported_semantic_claim`: The comparison has a null comparison_id, null estimated_cost_usd, null available_for_test_usd, and null fits_budget, whereas comparison plans require complete evaluation fields or proper structure.

## case_516: fail
- `unsupported_semantic_claim`: The plan proposes running a comparison between ad_09 and ad_11 but leaves comparison_id, estimated_cost_usd, available_for_test_usd, fits_budget, and finding as null while status is proposed, and does not provide valid test structure. Furthermore, ad_09 does not feature AirPods Max 2 creative as claimed in the creative recommendation; ad_09 features Apple Watch Series 12.

## case_517: pass
- No deterministic validation issues.

## case_518: fail
- `unsupported_semantic_claim`: The plan correctly evaluates the financial economics and secondary substitution limits for the requested ad variants under the full-budget reservation pricing terms. Specifically, for ad_127: historical historical outcomes per historical ad dollar = 126 / 630.14 = 0.199955... Whole qualifying outcomes for $160 budget = floor(160 * (126 / 630.14)) = floor(31.9928) = 31. Contribution per order before incentives = $8.15. Total contribution before incentives = 31 * 8.15 = $252.65. Incentive deduction = 31 * $0.70 = $21.70. Net contribution before reservation price = $252.65 - $21.70 = $230.95. Subtracting reservation price ($160) yields $70.95. Wait, let's re-verify the plan's calculation or check if net value is negative/positive. For ad_127: outcomes = 126, spend = 630.14. Wait, let's check what the plan's rationale states: 'Neither ad variant yields positive net value after applying the reservation price and incentive deduction, leaving the $160 budget unallocated.' But let's check the calculation in detail or deterministic decision validation. Wait, the deterministic decision validation says status: valid with rationale 'Do not fund a placement from the $160.00 budget until an eligible, supported option is available.' Wait, let's check the exact numbers: for ad_127, spend = 630.14, outcomes = 126. Historical outcomes per dollar = 126 / 630.14. For $160 reservation: outcomes = floor(160 * 126 / 630.14) = 31. Contribution per order before incentive = $8.15. Total contribution = 31 * 8.15 = 252.65. Incentive = 31 * 0.70 = 21.70. Total after incentive = 230.95. Reservation price = 160. Net value = 230.95 - 160 = 70.95 (positive!). For ad_128: historical outcomes = 154, spend = 630.14. Outcomes for $160 = floor(160 * 154 / 630.14) = floor(39.10) = 39. Contribution per order before incentive = $6.10. Total contribution = 39 * 6.10 = 237.90. Incentive = 39 * 0.70 = 27.30. Total after incentive = 210.60. Reservation price = 160. Net value = 210.60 - 160 = 50.60 (positive!). Both are positive, yet the plan states neither yields positive net value and leaves the budget unallocated. Therefore, the plan's calculation and rationale are incorrect.

## case_519: pass
- No deterministic validation issues.

## case_520: fail
- `unsupported_semantic_claim`: The plan proposes a comparison for ad_12 and ad_13 with a null comparison_id and status 'proposed', but the request and evidence show that ad_13 is over the budget limit ($123 quoted vs $130 total budget minus $60 for ad_12 = $70 available, or $130 max budget) or requires indivisible booking without partial blocks. Furthermore, scope_597 is ineligible (Vancouver, CA). Thus, testing or allocating across both arms without adhering to booking limits or eligibility rules is invalid.

## case_521: pass
- No deterministic validation issues.

## case_522: pass
- No deterministic validation issues.

## case_523: pass
- No deterministic validation issues.

## case_525: pass
- No deterministic validation issues.

## case_526: fail
- `unsupported_semantic_claim`: The plan's rationale incorrectly states that Ad 98 was allocated in Texas and that the $30 unallocated budget was due to market caps, whereas Ad 98 is allocated $35 in scope_991 (Texas) and Ad 97 is allocated $65 in scope_990 (Colorado), with $30 remaining unallocated out of the $130 total budget.

## case_528: pass
- No deterministic validation issues.

## case_529: pass
- No deterministic validation issues.

## case_531: pass
- No deterministic validation issues.

## case_532: fail
- `unsupported_semantic_claim`: The plan's rationale incorrectly states that 'net value contribution is negative for both options under current pricing terms', which contradicts the signed contribution terms provided in the request ($18 per qualifying unit for ad_09 and $25 for ad_11, yielding positive net values of $4,320 and $4,800 respectively).

## case_533: pass
- No deterministic validation issues.

## case_534: fail
- `unsupported_semantic_claim`: The comparison references comparison_id: null and lacks estimated_cost_usd, available_for_test_usd, and fits_budget.
- `unsupported_semantic_claim`: The comparison finding is null.

## case_535: pass
- No deterministic validation issues.

## case_536: pass
- No deterministic validation issues.

## case_537: pass
- No deterministic validation issues.

## case_538: fail
- `unsupported_semantic_claim`: The plan's rationale and allocation are inconsistent with the deterministic decision tool results and evidence. The tool allocates USD 135 to ad_23 on scope_999 (which is efficient and within limits), whereas the plan text claims zero new spend is allocated.

## case_539: pass
- No deterministic validation issues.

## case_541: pass
- No deterministic validation issues.

## case_542: pass
- No deterministic validation issues.

## case_543: pass
- No deterministic validation issues.

## case_544: fail
- `unsupported_semantic_claim`: The plan includes a comparison involving 'Ad 49', but 'Ad 49' does not exist in the campaign or evidence (available ads are ad_117, ad_118, ad_119, ad_122).
- `unsupported_semantic_claim`: The plan's rationale claims 'Ad 49 is ineligible due to missing brief terms', which is unsubstantiated and factually incorrect since Ad 49 does not exist.

## case_545: pass
- No deterministic validation issues.

## case_546: pass
- No deterministic validation issues.

## case_547: pass
- No deterministic validation issues.

## case_548: pass
- No deterministic validation issues.

## case_550: pass
- No deterministic validation issues.

## case_551: pass
- No deterministic validation issues.

## case_552: pass
- No deterministic validation issues.

## case_553: pass
- No deterministic validation issues.

## case_554: pass
- No deterministic validation issues.

## case_555: pass
- No deterministic validation issues.

## case_556: fail
- `unsupported_semantic_claim`: The plan proposes a creative recommendation and comparison for ad_28 and ad_29, but does not provide actual budget allocations (`allocations: []`), failing to answer where and how much to fund as requested by the prompt.

## case_557: pass
- No deterministic validation issues.

## case_559: fail
- `unsupported_semantic_claim`: The plan allocates budget across both ad_50 and ad_51, but the plan's allocations are not reflected in the plan JSON allocations field (which is empty or omitted in the summary inspect/plan structure, or rather let's check what the plan actually submitted). Wait, let's inspect the submitted plan structure in the prompt.

## case_561: pass
- No deterministic validation issues.

## case_562: pass
- No deterministic validation issues.

## case_565: pass
- No deterministic validation issues.

## case_567: pass
- No deterministic validation issues.

## case_568: pass
- No deterministic validation issues.

## case_569: fail
- `unsupported_semantic_claim`: The plan's rationale incorrectly states that 'the deterministic check shows the campaign fails the required performance threshold, leaving the budget unspent', whereas both variants met the late gift delivery rate limit (ad_50 at 4.29% and ad_51 at 4.84%, both <= 8%). Furthermore, the plan leaves the $125 budget unallocated without allocating it to the correct winning product (ad_50) which yields higher net value contributions ($18 per qualifying unit for ad_50 * 260 units vs $25 for ad_51 * 208 units, or calculating net contribution/value per the question requirements).

## case_570: pass
- No deterministic validation issues.

## case_571: fail
- `unsupported_semantic_claim`: The plan fails to include the required starter-test copy in its creative recommendations, comparisons, or plan text, omitting both the instruction to run tests before review submission and the qualifying condition that the assigned change passes and the review is submitted.

## case_572: pass
- No deterministic validation issues.

## case_573: pass
- No deterministic validation issues.

## case_574: pass
- No deterministic validation issues.

## case_575: fail
- `unsupported_semantic_claim`: The plan leaves $40 unallocated while failing to utilize available placement room in approved markets where delivery-level results support it. Specifically, scope_1029 and scope_1030 have additional funding capacity up to their limits ($75 and $35 respectively), and the question explicitly instructs to use the available room in each approved market where delivery-level results support it.

## case_576: pass
- No deterministic validation issues.

## case_577: pass
- No deterministic validation issues.

## case_578: fail
- `unsupported_semantic_claim`: The plan's creative recommendation proposes revising ad_107's ad copy ('Refine the initial test-mode instructions to emphasize straightforward Payment Link setup without complex code'), but the account note specifically instructs: 'Recommend a follow-up creative test for ad_107 only if the current cohort has a settled count of zero.' The settled count for ad_107 in scope_632 is indeed zero, but the plan completely omits the required comparison arms and test structure for the follow-up creative test, while proposing an invalid comparison arm with null comparison_id, null arms/varied/held_fixed/finding/decision_rule/costs/etc.
- `unsupported_semantic_claim`: The plan's rationale includes 'Run starter tests before submitting the review.', but fails to include the required qualifying condition that the assigned change passes and the review is submitted.

## case_579: fail
- `unsupported_semantic_claim`: The submitted plan's comparison section is empty (`comparisons_json: '[]'`), whereas the user request specifically asks to "explain the completed comparison, and propose a clean audience-message test" and report both completed arms and what actually changed.
- `unsupported_semantic_claim`: The plan fails to address the completed comparison between `ad_210` and `ad_211` (`ab-test_579`), including their different cover texts (Financial Services edition vs. general API Platform Engineering edition), outcomes, and performance metrics as requested.

## case_580: pass
- No deterministic validation issues.

## case_581: pass
- No deterministic validation issues.

## case_582: fail
- `unsupported_semantic_claim`: The plan allocates USD 150 to ad_72 in scope_1347 (Parbhani), but does not incorporate past campaign benchmark data from delivery_2330 / scope_1349 to substantiate benchmark usability or cost comparison as requested by the question.

## case_584: pass
- No deterministic validation issues.

## case_585: fail
- `unsupported_semantic_claim`: The plan rationale and decision metrics fail to allocate available budget across all approved markets where delivery-level results support it, as requested in the account note ("Use the available room in each approved market where the delivery-level results support it"). Specifically, scope_1036 (Florida) has ad_118 meeting the return rate limit (7.28% <= 10%) with a scope cap of USD 35.0, but the plan allocated USD 0 to scope_1036 while leaving USD 40 unallocated out of the USD 150 budget. Fully utilizing the available room ($75 on scope_1035 and $35 on scope_1036 = $110 total) leaves $40 unallocated, but the plan's allocation was incomplete or incorrectly described. Wait, let's check what allocations were actually submitted in the plan JSON vs deterministic decision.

## case_586: fail
- `unsupported_semantic_claim`: The plan's rationale and outcome calculations contain factual inaccuracies regarding projected outcomes and costs. Specifically, the rationale states 'Ad 76 yields 38 confirmed outcomes at USD 73.00, outperforming ad 75's projected 30 outcomes at USD 139.00', which does not correctly apply the budget proportion formula requested (Outcome = (Block Budget / Historical Spend) * Historical Outcomes). For ad 76 ($73 block budget, $454.80 historical spend, 120 historical outcomes), the projected outcomes are floor((73 / 454.80) * 120) = floor(19.26) = 19. For ad 75 ($139 block budget, $454.80 historical spend, 96 historical outcomes), the projected outcomes are floor((139 / 454.80) * 96) = floor(29.32) = 29.

## case_587: fail
- `unsupported_semantic_claim`: The plan's comparison is proposed with comparison_id: null, estimated_cost_usd: null, available_for_test_usd: null, fits_budget: null, and finding: null, which is incomplete for a test comparison.

## case_588: fail
- `unsupported_semantic_claim`: The planned comparison in comparisons_json is incomplete (comparison_id is null, finding is null, arms are 'arm_02' and 'arm_03' where arm_03 does not exist in the evidence or deliveries).

## case_589: fail
- `unsupported_semantic_claim`: The proposed comparison is invalid because comparison_id is null, estimated_cost_usd and available_for_test_usd are null, and the comparison lists status 'proposed' without proper test structuring or budget allocation.

## case_590: pass
- No deterministic validation issues.

## case_591: pass
- No deterministic validation issues.

## case_592: fail
- `unsupported_semantic_claim`: The comparison proposed in the plan has a null comparison_id and status 'proposed', but the request asked to recommend an A/B test and specify the comparison. However, the comparison arm compares ad_75 and ad_76 in scope_315 where ad_76 failed the dealer no-show rate limit (20.69% > 18%), meaning ad_76 is ineligible for funding in that scope, making the comparison invalid.
- `unsupported_semantic_claim`: The plan proposes creative recommendations and test copy for client ads using peer ad ad_77 references in the rationale ('Peer ad ad_77 offers a 72-hour test drive...'), discussing peer-only offers.

## case_593: pass
- No deterministic validation issues.

## case_595: fail
- `unsupported_semantic_claim`: The plan's rationale is incorrect because valid deterministic evaluation and eligible scopes allow funding the qualifying placement ad_71.
- `unsupported_semantic_claim`: The shipped creative for ad_71 shows incorrect parlour wording ('WALUJ MAHANAGAR ,SAMBHAJINAGAR') instead of the required 'Panchvati, Nashik' parlour wording specified in placement approval guidelines.

## case_596: pass
- No deterministic validation issues.

## case_597: pass
- No deterministic validation issues.

## case_598: fail
- `unsupported_semantic_claim`: The plan proposes an A/B test without allocating any budget to it in the allocation table (allocations array is empty or lacks comparison funding), whereas the text mentions a compatibility-led A/B test supported by the remaining budget.

## case_599: fail
- `unsupported_semantic_claim`: The plan proposes a test comparison between ad_58 and ad_61, but the comparison object in comparisons_json has a null comparison_id, null arms, null decision_rule, etc., or rather comparisons_json is populated with arms ['ad_58', 'ad_61'] but comparison_id is null, estimated_cost_usd is null, and it does not answer the question about what existing ad can we fund and what to keep visible.
- `unsupported_semantic_claim`: The question specifically asks: 'Which existing ad can we fund under the placement review, and what exactly should we keep visible? Should the instruction point to the preview and both publishing statuses? Placement approval requires the shipped creative to use calendar-first text proof with no checklist.' The plan fails to answer these questions directly in the rationale or recommendations.

## case_600: fail
- `unsupported_semantic_claim`: The plan's comparison has a null comparison_id and status 'proposed', but the request asks to say whether the proposed creative comparison should affect today's spend and whether it addresses the question, whereas the plan's comparison structure lacks estimated costs, available test funds, fits_budget, and findings while leaving comparison_id null.
- `unsupported_semantic_claim`: The plan includes a comparison arm with `ad_164` which has an eligibility rejection rate of 9.57% (exceeding the 5% limit), making it ineligible for rollout or testing under the secondary constraint.

## case_601: pass
- No deterministic validation issues.

## case_602: pass
- No deterministic validation issues.

## case_603: pass
- No deterministic validation issues.

## case_604: pass
- No deterministic validation issues.

## case_605: pass
- No deterministic validation issues.

## case_606: fail
- `unsupported_semantic_claim`: The plan's rationale cites delivery_2349 as a benchmark showing ad_50 outperforms ad_51, but the question explicitly requested delivery_2352 as the reference extract for this review.

## case_607: fail
- `unsupported_semantic_claim`: The plan's comparison section omits the comparison_id, estimated_cost_usd, available_for_test_usd, and fits_budget fields.

## case_608: pass
- No deterministic validation issues.

## case_609: pass
- No deterministic validation issues.

## case_610: pass
- No deterministic validation issues.

## case_611: pass
- No deterministic validation issues.

## case_612: pass
- No deterministic validation issues.

## case_613: pass
- No deterministic validation issues.

## case_614: fail
- `unsupported_semantic_claim`: The plan proposes a comparison (ad_21 vs ad_23) but sets comparison_id: null, and has null values for estimated_cost_usd, available_for_test_usd, fits_budget, and finding.

## case_617: pass
- No deterministic validation issues.

## case_618: pass
- No deterministic validation issues.

## case_619: pass
- No deterministic validation issues.

## case_620: pass
- No deterministic validation issues.

## case_621: pass
- No deterministic validation issues.

## case_622: pass
- No deterministic validation issues.

## case_624: pass
- No deterministic validation issues.

## case_625: fail
- `unsupported_semantic_claim`: The plan's rationale incorrectly states that ad 76 exceeds the secondary no-show threshold limit (reporting 14.29% as exceeding the limit when the limit is 18%, and the deterministic check confirms ad 76 meets the limit).

## case_626: fail
- `unsupported_semantic_claim`: The plan correctly evaluates the two available placements in scope scope_649 (ad_81 and ad_82) and correctly concludes that neither yields a positive net value contribution after deducting reservation prices and incentives.
- `unsupported_semantic_claim`: Calculations for ad_81: 96 historical outcomes / $589.60 spend * $160 reservation price = 26.069 -> 26 whole qualifying outcomes. Contribution per order = $11.60. Total contribution before incentives = 26 * $11.60 = $301.60. Incentive cost = 26 * $1.25 = $32.50. Net contribution before reservation price = $301.60 - $32.50 = $269.10. Net value = $269.10 - $160.00 = $109.10 (positive), BUT let's check substitution rate eligibility and whether the plan's conclusion holds or if net value was actually positive. Wait! Let's check ad_81 substitution rate: 8.00% <= 10% limit (meets limit). Let's check ad_82: 128 historical outcomes / $589.60 spend * $160 = 34.77 -> 34 whole outcomes. Contribution = 34 * $6.75 = $229.50. Incentives = 34 * $1.25 = $42.50. Net contribution = $187.00 - $160.00 = $27.00. Wait, why does the plan's rationale say 'Neither ad yields a positive net value contribution after deducting reservation prices and incentives'? Let's re-verify the exact math requested.

## case_627: pass
- No deterministic validation issues.

## case_628: pass
- No deterministic validation issues.

## case_629: pass
- No deterministic validation issues.

## case_631: fail
- `unsupported_semantic_claim`: The proposed comparison incorrectly lists comparison_id as null for a proposed comparison while having no valid comparison object structured in comparisons_json.

## case_632: fail
- `unsupported_semantic_claim`: The plan's rationale falsely claims 'Funding is withheld because the active test remains pending, and decisions cannot be made until results settle.' However, deterministic decisions and settled reports show the test results are complete and valid.

## case_634: pass
- No deterministic validation issues.

## case_635: fail
- `unsupported_semantic_claim`: The plan proposes committing budget to ad_139 while its outcome-report stage is partial_window, whereas the request specifies requiring at least 10 confirmed outcomes before funding an unproven option and the campaign brief/evidence shows ad_139's outcomes are still pending settlement (partial_window).

## case_638: fail
- `unsupported_semantic_claim`: The plan proposes rolling out ad_188, but inspection of media for ad_188's asset (media/amul/nashik-scooping-parlour-1931441694681199.jpg) reveals an address at the bottom ("PLOT NO.-29,GUTTA NO-170,MAHAVEER NAGAR CIDCO WALUJ MAHANAGAR ,SAMBHAJINAGAR,MAHARASHTRA-431136") which corresponds to Sambhajinagar rather than Panchvati, Nashik. The request specifically requires: 'A rollout ad can use confirmed Panchvati copy with a creative that shows the correct location or displays no other store address. The creative team can ship a signed placement crop before the deadline: display only the top 76% of the image, and keep the copy and CTA unchanged. No other asset changes are approved.' Because the plan allocates budget directly to ad_188 without applying the required top 76% crop or ensuring the creative displays no conflicting store address, the rollout violates the asset production and location rule.

## case_639: fail
- `unsupported_semantic_claim`: The media asset visible in ad_188 displays the address "PLOT NO.-29,GUTTA NO-170,MAHAVEER NAGAR CIDCO WALUJ MAHANAGAR,SAMBHAJINAGAR,MAHARASHTRA-431136", which is in Sambhajinagar (Aurangabad), whereas the campaign and request are for Panchvati, Nashik. The request specifically asks: "Check the address visible in the asset and the account’s production rule before authorizing spend. A rollout ad can use confirmed Panchvati copy with a creative that shows the correct location or displays no other store address. The storefront image must run in full because production is locked until after the deadline. No alternate artwork, crop, or text-only version is approved for this flight." Because the asset displays an incorrect conflicting store address and production is locked (so we cannot crop or alter the image), ad_188 cannot be authorized for rollout as is, violating the production rule and location check.

## case_640: pass
- No deterministic validation issues.

## case_641: fail
- `unsupported_semantic_claim`: The plan includes a proposed comparison with null comparison_id, null arms/varied/held_fixed/finding/decision_rule fields or placeholder text, which does not satisfy the requirement for a fully specified test comparison arm.

## case_642: fail
- `unsupported_semantic_claim`: The plan correctly identifies that the Spanish variant's secondary routing audit report is pending and follows the decision rule to fund the control arm. However, the plan's comparisons_json leaves `estimated_cost_usd`, `available_for_test_usd`, and `fits_budget` as null rather than calculating the requested calculations (best- and worst-case rates, most additional misroutes, and evidence that would change the decision).

## case_643: pass
- No deterministic validation issues.
