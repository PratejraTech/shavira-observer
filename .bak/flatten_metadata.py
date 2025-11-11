import json
import tqdm

def flatten_metadata(obj):
    meta = obj.pop("metadata", {})
    for k, v in meta.items():
        obj[f"metadata_{k}"] = v
    return obj

with open("/Users/nullzero/repos-0x0/COMPILAR/pilar_rag_500_array.json") as f:
    payload = json.load(f)

for item in payload:
    props = item["metadata"]
    props = flatten_metadata(props)
    item["metadata"] = props

with open("weaviate_batch_pilar_rag_flattened.json", "w") as f:
    json.dump(payload, f, indent=2)