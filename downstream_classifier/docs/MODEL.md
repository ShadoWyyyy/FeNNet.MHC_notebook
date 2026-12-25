# A classifier on pretrained embeddings

[Setup](SETUP.md) · [Training](TRAINING.md) · [Evaluation](EVALUATION.md)

The supervised task is to score a peptide for a given HLA allele, using the surrounding protein sequence as context. Each example has four 480-dimensional vectors.

| Input | Representation | Updated during training? |
| --- | --- | --- |
| HLA allele | Precomputed HLA embedding *h* | No |
| Peptide | Peptide encoder output *p* | Yes |
| Left and right flanks | Two outputs of a shared flank encoder | Yes |

The peptide and flank encoders start from the same pretrained peptide weights but have separate parameters. Sharing the flank encoder between the two sides gives each side the same representation function. Their order is preserved in the head.

## Feature construction

| Features in concatenation order | Width |
| --- | ---: |
| HLA and peptide vectors | 960 |
| Elementwise absolute difference and product | 960 |
| Cosine similarity and Euclidean distance | 2 |
| Left flank, right flank and their mean | 1,440 |
| **Total** | **3,362** |

The [reference head](https://github.com/FennOmix/FennOmix.MHC/blob/a5323dbb6dd632d15feac112d32d29cb852bf080/fennomix_mhc/binding_classifier.py#L552-L626) maps **3,362 → 512 → 128 → 1**. Each hidden layer uses ReLU and dropout (0.2). The output is a logit. Training uses weighted binary cross-entropy with logits; inference applies a sigmoid.

## Try a different head

The example uses synthetic tensors to show the interface. Replace the four tensors with batches of aligned embeddings, one row per HLA-peptide example. This requires the [Python package](SETUP.md#training-environment) but no weights.

```python
import torch
from fennomix_mhc.binding_classifier import PairClassifierHead

h, p, left, right = (torch.randn(8, 480) for _ in range(4))
features = PairClassifierHead.build_pair_features(h, p, left, right)
assert features.shape == (8, 3362)

# A linear baseline on the same features
head = torch.nn.Linear(features.size(-1), 1)
logits = head(features).squeeze(-1)
assert logits.shape == (8,)
```

With only `h` and `p`, `build_pair_features(h, p)` returns 1,922 features. For a head-only comparison, reuse the same fixed features and data split for both heads. For joint fine-tuning, compute the peptide and flank features inside the training loop so gradients reach those encoders. The [training API](https://github.com/FennOmix/FennOmix.MHC/blob/a5323dbb6dd632d15feac112d32d29cb852bf080/fennomix_mhc/pipeline_api.py#L1080-L1214) uses the package head; the example above is a separate PyTorch module.
