# First 50 evaluation

1. Preserve evaluations/evaluation_dataset.py and select TEST_CASES[:50] in evaluations/evaluation.py.
2. Fix client initialization, bulk example creation, unique thread IDs and the module entry point. Match LangSmith examples by question and answer in local order. Leave existing examples intact.
3. Isolate each case. Grade correctness against its reference answer and groundedness against the actual tool responses.
4. Test with a reordered dataset, missing examples and extra rows. Check that case 50 is suspension and retaliation is excluded. Run the module and inspect results for errors and both scores.
