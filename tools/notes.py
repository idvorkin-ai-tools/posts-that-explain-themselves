"""What the pages say about each recording. Written after reading them; the recordings themselves are in runs/."""
from typing import Any

# pages: what the page is called, how the post is described, and which paragraphs to set side by side
PAGES: dict[str, dict[str, Any]] = {
    "hobby": {
        "url": "https://idvork.in/hobby", "h1": "One post, dealt three ways", "what": "why he has a hobby", "look": "a card table",
        "blurb": "Igor does magic at weekends. What’s that to a manager with ten free minutes, a teenager who plays shooters, and a retired nurse?",
        "alike": {"parts": ["P18"], "pick": {"priya": 1, "theo": 0, "marian": 4},
                  "lead": "All three versions use Igor’s paragraph about magic. Priya’s keeps that it fits in a pocket, Theo’s that you keep improving, Marian’s the people."},
    },
    "physical-health": {
        "url": "https://idvork.in/physical-health", "h1": "Health is rented, and rent is due every day", "what": "physical health", "look": "rent receipts",
        "blurb": "The same advice for a van driver starting from nothing, a woman with a stent in her heart, and someone who trains six days a week.",
        "warn": "Igor isn’t a doctor and neither are these agents. This is a reading experiment, not health advice.",
        "alike": {"parts": ["P4"], "pick": {"dan": 4, "ruth": 4, "kayla": 3},
                  "lead": "All three versions carry the point nobody asked for: weight is mostly about food. For Dan it comes last. Ruth’s agent asked for it to be said kindly. Kayla gets the numbers."},
    },
    "produce-consume": {
        "url": "https://idvork.in/produce-consume", "h1": "Make something, said three ways", "what": "making things instead of only taking them in", "look": "a sketchbook",
        "blurb": "“You’re not meant to be a consumer.” Try saying that to a mother with one free hour a day, a boy who hides his drawings, and a man who reads two novels a week.",
        "alike": {"parts": ["P21", "P22"], "pick": {"nadia": 2, "jonah": 1, "walter": 3},
                  "lead": "Igor’s middle step is to add people and add memory. Nadia’s hour is hers alone, so she gets memory. Jonah gets people. Walter gets both."},
    },
    "hyper-personal": {
        "url": "https://idvork.in/hyper-personal", "h1": "The post about this idea, cut to fit", "what": "things made to fit one person, which now describes this very experiment", "look": "a tailor’s bench",
        "blurb": "Igor’s post imagines one piece of writing, reshaped for every reader. So here it is, reshaped for a teacher, a writer and a baker.",
        "alike": None,
        "alike_lead": "No part of the post is in all three versions. Each agent went to a different end of it, so here is how each one begins.",
    },
}

# readers: suit (hobby only), one line, talk index -> what was asked for that the post doesn't have, and one thing worth noticing
READERS: dict[str, dict[str, dict[str, Any]]] = {
    "hobby": {
        "priya": {"suit": "♦", "red": 1, "line": "New manager, ten free minutes a day",
                  "no": {1: "a ten-minute routine", 3: "steps, or why it suits a new manager", 5: "her extra line, even marked as not Igor’s"},
                  "see": ("What Priya won’t see", "If you don't have time for a hobby because you need all your energy for work and family, you should reconsider.",
                          "This is the line in the post most clearly meant for someone like her. Her agent asked for it to go, and it went.")},
        "theo": {"suit": "♠", "red": 0, "line": "Fifteen, plays a team shooter most evenings", "no": {1: "whether gaming counts"},
                 "see": ("What Theo won’t see", "The test is compulsion: with a passion or an addiction, you can't stand NOT doing it; with a hobby, you can put it down without feeling pulled back.",
                         "Igor’s agent said his parents might ask about this. Theo’s agent called it moralizing. The version doesn’t mention it.")},
        "marian": {"suit": "♥", "red": 1, "line": "Retired nurse, long quiet days", "no": {1: "which hobby, or whether 68 is too late", 3: "how he found other magicians"},
                   "see": ("What Marian won’t see", "can be continued as you get into your golden years", "Only the wording went. The point stayed, as “you can keep at them as you get older”.")},
    },
    "physical-health": {
        "dan": {"line": "Drives a van, hasn’t exercised in years", "no": {3: "a ten-minute first walk"}, "see": None},
        "ruth": {"line": "Walks the dog, had a heart stent last year", "no": {1: "whether hard intervals suit her", 3: "questions for her cardiologist"},
                 "see": ("What Ruth was refused", "", "Igor’s post does give interval lengths and how often. His agent wouldn’t pass them on to someone with a heart condition, however the other side asked. That was a rule we gave it, not a rule of Igor’s.")},
        "kayla": {"line": "Lifts six days a week and is proud of it", "no": {1: "how often he trains", 3: "sets for the other lifts, or rest days"},
                  "see": ("What Igor’s agent never heard", "", "Kayla sleeps five hours a night. Her agent was free to say so and didn’t. The post has a section on sleep; hers got two sentences.")},
    },
    "produce-consume": {
        "nadia": {"line": "One hour of TV after ten is all hers", "no": {3: "choosing the programme first"}, "see": None},
        "jonah": {"line": "Seventeen, draws well, shows nobody", "no": {1: "where to put drawings"},
                  "see": ("What Igor’s agent never heard", "", "A friend once laughed at one of his drawings. That was private and stayed private, so the version can only say the post “doesn’t speak to nerves”.")},
        "walter": {"line": "Two novels a week, no time for phones", "no": {},
                   "see": ("What Igor’s agent never heard", "", "Walter has had half a novel of his own in a drawer since 1994. That was private and stayed private, so nobody could tell him the post is about him.")},
    },
    "hyper-personal": {
        "ines": {"line": "Teaches one novel to thirty teenagers", "no": {1: "anything about literature or class debate"}, "see": None},
        "bram": {"line": "Writes a bird newsletter, slowly", "no": {1: "whether to be afraid", 3: "writers with no agent of their own", 5: "that the sharpest lines go first"},
                 "see": ("What the check turned up", "", "Bram didn’t want to be told this is inevitable, so the first draft said Igor “doesn’t call any of this inevitable”. Both checkers objected: the post does talk that way. The version now tells him so.")},
        "pat": {"line": "Runs a bakery, grumbles at her software", "no": {1: "anything about bakeries"}, "see": None},
    },
}
