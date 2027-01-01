from jinja2 import Environment, PackageLoader

env = Environment(
    loader=PackageLoader("metrics.mimic"),
    autoescape=True,
    trim_blocks=True,
    lstrip_blocks=True,
)

system_prompt_template = env.get_template("system_prompt.jinja")

MOOD_TEMPLATES = {
    "Average": "mood_average.jinja",
    "Drunk": "mood_drunk.jinja",
    "Laconic": "mood_laconic.jinja",
}
