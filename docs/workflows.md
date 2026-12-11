# Local workflow planning
The workflow module orders generic tasks by dependency without executing them. Example:

```python
from workflow import plan
print(plan({"review": ["collect"], "collect": []}))
# ['collect', 'review']
```

Unknown dependencies and cycles raise ValueError. This module is a building block, not a full AI orchestration service. Keep task names generic. Human review is required before admissions submissions, payments or publication.
