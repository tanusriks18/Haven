
from app.prompts import get_mode_prompt

modes = ["Listen", "Reflect", "Suggest"]

for mode in modes:
    print("\n" + "=" * 40)
    print("MODE:", mode)
    print("=" * 40)

    prompt = get_mode_prompt(mode)
    print(prompt)
