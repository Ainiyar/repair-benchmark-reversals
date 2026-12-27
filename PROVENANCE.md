# Data sources and transformations

The authors of each collection retain credit for their data. The paper and supplement describe the selection and interpretation of the observations. These links identify the inputs for readers who want to repeat collection. No downloads are necessary for the offline recount.

## Sources

- [Nebius, SWE-rebench V2](https://huggingface.co/datasets/nebius/SWE-rebench-V2), [V2.1](https://huggingface.co/datasets/ibragim-bad/SWE-rebench-V2.1) and [Nebius, SWE-rebench leaderboard](https://huggingface.co/datasets/nebius/SWE-rebench-leaderboard). We used the distributed task metadata, production and test diffs, version identifiers and test lists.
- [White Circle, cleaned tasks](https://huggingface.co/datasets/whitecircle/swe-rebench-v2-clean-python-tasks) at revision 17038e42 and [White Circle, GLM-5.1 PI agent successful traces](https://huggingface.co/datasets/whitecircle/swe-rebench-v2-glm-5.1-pi-agent-successful-traces) at revision 0212a89e. The study joins task identifiers and reconstructs selected edits from recorded steps.
- For these five resources the dataset cards identify [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The transformed tables, comparisons, figure panels and intervention outcomes reflect the present study. No endorsement by the providers is implied. Individual software projects may have separate terms.
- [ChainSWE snapshot](https://huggingface.co/datasets/C-lister/ChainSWE/commit/dcaa484eca5b38caca71420712b1b194c1235d6e) and [paper](https://aclanthology.org/2026.emnlp-main.371/) for discovery and the repository overlap analysis. [SWE-bench](https://huggingface.co/datasets/princeton-nlp/SWE-bench) for the control comparison.
- [SWE-rebench task builder](https://github.com/SWE-rebench/SWE-rebench-V2/tree/c24af324a648fe21673b253f628e42b5d596040f/lib/harbor_tasks) and [comparison revision](https://github.com/SWE-rebench/SWE-rebench-V2/tree/5792b7851d20bb30b60bf5841834cacd6ce07582/lib/harbor_tasks). The recorded parser and grading outcomes can be checked offline.
- Upstream projects and contributors supply the PRs and source histories identified in the tables. A task ID encodes the owner, repository and PR number. The sample ledger also gives the PR diff URL. A live PR URL may change over time.

## Contents of this distribution

The archive contains derived research records, names of evaluated tests, selection and outcome tables, analysis programs and plotting code. We removed machine-specific paths, diagnostic logs and patch text from the trajectory analysis. For the within-task duplicate counts, we grouped the original reconstructed diff files by byte equality before export. The offline analysis reads those group assignments. It cannot verify the diff bytes independently. The event files are observations, so a recount does not reconstruct the original software environments or remote evaluation service.

Consult the linked sources for original repositories, benchmark releases and trajectories. No rights to upstream material are granted beyond its applicable terms.
