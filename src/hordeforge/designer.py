"""Local model worker. Outputs structured project choices only, never executable code."""
import json
from pathlib import Path
import sys

from llama_cpp import Llama, LlamaGrammar


def main():
    model = next((Path.home()/".lmstudio/models").rglob("DeepSeek-R1-0528-Qwen3-8B-Q4_K_M.gguf"))
    task = json.loads(sys.stdin.readline())
    llm = Llama(model_path=str(model), n_ctx=1536, n_threads=5, verbose=False, seed=10)

    def choose(instruction, schema):
        prompt = (f"<｜begin▁of▁sentence｜><｜User｜>{instruction}\nUser request: {task}\n"
                  "Reply with compact JSON only.<｜Assistant｜><think>\n</think>\n")
        result = llm(prompt, max_tokens=170, temperature=0,
                     grammar=LlamaGrammar.from_json_schema(json.dumps({
                         "type":"object", "properties":schema, "required":list(schema),
                         "additionalProperties":False}), verbose=False))
        return json.loads(result["choices"][0]["text"])

    plan = choose("Plan a single-user offline browser app. Use money for expenses or budgets, "
                  "log for numeric logs, checklist for tasks, habits or lists, notes for text records, "
                  "unsupported for other projects or requests needing accounts, servers or integrations. "
                  "Give a short project title.", {
                      "type":{"enum":["money","log","checklist","notes","unsupported"]},
                      "title":{"type":"string","maxLength":42}})
    print(json.dumps(plan), flush=True)
    if plan["type"] == "unsupported":
        return
    design = choose("Design the " + plan["type"] + " app. Pick the singular word for one entry "
                    "(expense, task, etc), unit (USD for dollars, km for distance, empty if none), "
                    "theme and exactly three useful category names. Keep labels very short.", {
                        "entry":{"type":"string","maxLength":22},
                        "unit":{"type":"string","maxLength":8},
                        "theme":{"enum":["purple","blue","green","orange","pink","black"]},
                        "categories":{"type":"array","minItems":3,"maxItems":3,
                                      "items":{"type":"string","maxLength":20}}})
    print(json.dumps(design), flush=True)


if __name__ == "__main__":
    main()
