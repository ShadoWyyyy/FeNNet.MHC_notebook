# Historical protocol and interpretation

## Model and supervised objective

The formal package implements a 480-dimensional representation. The peptide-
HLA block concatenates h, p, abs(h-p), h*p, cosine similarity and Euclidean
distance (1922 dimensions). Adding the left flank, right flank and their mean
gives 3362 features. The head is 3362 -> 512 -> 128 -> 1 with dropout 0.2 and
BCEWithLogitsLoss. Its positive weight is automatically computed from the
supported training-label distribution (observed 6.2537725173675724 for Figure 4b).

Peptide/flank encoders are separate, initialized from the same pretrained
peptide model in the pretrained condition; left/right share the flank encoder.
HLA is the pretrained fixed library, never jointly unfrozen in these final
Figure 4b/4d configurations. Earlier staged/joint-HLA trials are not the final
best run and are not substituted for it.
Archived configuration establishes the pretrained/random initialization choice,
but does not contain a launch-time hash of every initialization file. The
currently supplied encoder/library assets are checksum-pinned and verified
compatible; their present hashes alone do not establish a historical
launch-time file identity that was never recorded.

## Split and preprocessing order

The original MUNIS V1 el_train.csv is label/length/allele-name validated, then
stratified by **label**, using validation_fraction=0.05 and random_state=42.
It is not an allele-stratified, peptide-grouped, newly randomized split. The
exact archived pool/validation bytes, including source_row_index, are verified.
Unsupported HLA alleles are filtered later by the classifier or balanced
sampler. This ordering must not be changed to make new subsets.

The 4,092,504-row pool contains 3,532,377 classifier-supported rows. The
215,394-row validation file yields 185,982 supported rows. Figure 4b includes
156 supported training/combined alleles; balanced sampling retains the 152
training alleles having both labels. Some combined metadata report 153 alleles
because validation is included in that statistic; this is not 153 sampled
training alleles. Library rows/allele_detail are never deduplicated here.

## Optimization and checkpoint selection

Figure 4b uses one supervised stage from pretrained peptide/flank initialization,
not a resume from the prior speed or staged-HLA checkpoint. AdamW parameter
groups use head LR 5e-4 and each encoder LR 1e-5, weight_decay=1e-5. Maximum
5 epochs, batch_size=1024, embedding_batch_size=1024, scheduler=none. The HLA
encoder learning rate in metadata is inactive because that encoder is frozen.

The checkpoint is selected using the implementation's **pooled validation
average precision**, not median per-allele test AP. Improvement must exceed
min_delta=1e-4; patience=1. The archived winning epoch is 5. Training validation
AP/AUROC retain the historical implementation and tied-score behavior; these
are not silently replaced by sklearn metrics to select a new checkpoint.
Test evaluation separately uses the archived sklearn per-allele evaluator.
The inherited selector falls back to negative validation loss if validation
AP is NaN; the archived best-run validation AP is finite.

Figure 4d repeats target n=10,100,1000 and subset seeds 1,2,3. Pretrained uses
the Figure 4b schedule; scratch changes maximum epochs to 8, head LR to 1e-3,
and encoder LRs to 1e-4. No other arm is silently substituted. These differing
optimization budgets are intentional historical settings, not a controlled
identical-budget causal isolation of initialization alone.

## Randomness

The runner's seed controls subset sampling (`numpy.default_rng(seed)` and the
final pandas shuffle). All archived training metrics record random_state=42,
which controls an internal split when one is needed; explicit fixed validation
is used here. The pinned mhc_binding_model module also initializes Python,
NumPy and Torch RNGs to 1337 at import. The historical CLI does not expose a
full per-run deterministic training seed controlling every CUDA operation.

Consequently, the three sampling seeds must not be described as three
independent initialization seeds, and the current compatible package commit
does not establish bitwise reproducible historical training trajectories.
The exact historical training Git commit and original balanced-subset hashes
were not captured. The later observed server environment is not a historical
training environment lock.
The research-source snapshots were collected after the experiments; their
hashes and the run metadata establish the preserved implementation and
settings, not timestamped proof of every source byte at the original launch.

## Scoring and archived learning curve

Evaluate all 250,296 test rows; group by original mhc and compute sklearn
average_precision_score and roc_auc_score per allele. Skip only groups with
one label, as the original evaluator does; all 24 test alleles have both.
Report median AP and median AUROC. Figure 4b archived scores reproduce
0.9472094334833043 / 0.9808848190275514.

For each Figure 4d target/arm, average the three **run-level median** metrics
and use the sample standard deviation (`ddof=1`). Do not pool all run scores
first or take the median across runs as a substitute. The archived Figure 4d
row-level predictions are unavailable; only the run-level metrics and their
aggregation can currently be independently checked.

## Empty flank context

The upstream files include empty left/right cells (counts in DATA_MANIFEST.csv).
The historical training preprocessing accepts these. The current pinned
**predictor** explicitly rejects unknown empty context unless the caller has
confirmed true protein boundaries. No automatic fill or classifier-to-distance
fallback is added. The new launcher/optional shell variable makes this
confirmation explicit; it is not evidence that every empty cell has already
been independently validated against its full protein. Resolve this before
running the full new prediction workflow. Archived-score evaluation needs no
reinterpretation or model execution.
