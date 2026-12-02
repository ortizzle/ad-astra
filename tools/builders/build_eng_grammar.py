# Sedona's English 8 grammar test practice — four parts on a new
# "Grammar Test" shelf, built from the class's "Grammar Test practice" deck
# (Drive, English 8 folder, uploaded as a .pptx).
#
# The deck is 28 practice items (a quotation, a task, and the answer in the
# speaker notes). It has no definitions of its own, so the RULE cards here are
# ours and flagged `added`; cards that show one of the deck's own sentences
# with its analysis are `source`. Every graded question uses a FRESH sentence:
# the deck is the class's practice, this app is extra (the standalone rule).
#
# The deck's answers were re-derived item by item. Where its key looks wrong
# or reads two ways, the point is taught on a card and graded NOWHERE (the
# v141 / v203 rule: a question that drills her against the answer key is
# worse than none). Those points:
#   * "by drinking from the cup of bitterness and hatred -> D.O": the gerund
#     phrase is the object of the preposition "by", not a direct object.
#   * the electric-shock item is keyed both "adv infinitive -> electric shock"
#     and "adj. -> electric shock" on two slides; an adverb cannot modify a
#     noun. Graded here only in the clean purpose shape (after a verb, no
#     noun in between), which matches the deck's own Hero-of-Time answer.
#   * the model "I wanted to go fishing where the ... monster was rumored to
#     be" is given as an infinitive + ADJECTIVE clause; a "where" clause after
#     a verb, with no noun to modify, is usually called an adverb clause.
#   * "that Animal Farm would need a broker and that the commissions..." is
#     keyed "e.r -> anyone"; those are noun clauses, direct objects of
#     "realized".
#   * the Hunger Games item keys only "waiting motionless..."; "landing on my
#     back" is a second participial phrase modifying "I".
#   * "filling the air ... -> Poison" can also be read as modifying the drakon
#     or the whole scene; not graded.
# Run: python3 tools/builders/build_eng_grammar.py
import sys, os, json, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from unit_common import card, q, build, REPO

SRC = 'Grammar Test practice deck (Drive, English 8)'


def qq(Q, lv, text, opts, ans, hint, steps, main, tip):
    q(Q, lv, text, opts, ans, hint, steps, main, tip, frm='added')


def table(C, t):
    C[-1]['graph'] = {'table': t}


def finish(path):
    """build() writes the house defaults (draft, quarter 1). These ship LIVE
    by Chris's instruction (2026-12-02), so `status` is removed outright, and
    they are second-quarter material."""
    fp = os.path.join(REPO, path)
    d = json.load(io.open(fp, encoding='utf-8'))
    for u in d['records'].values():
        u.pop('status', None)
        u['quarter'] = 2
    io.open(fp, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1))


def ship(C, Q, uid, title, path, summary, why, objectives, note, nxt):
    build('ad-astra', C, Q, uid, title, 'english', summary, why, objectives, note, nxt,
          path, SRC, SRC, offset_hours=3, round_=10, prep_=True, libv_=1)
    finish(path)


NOTE_TAIL = (' The deck itself prints no test date, so check the date with her teacher. '
             'Every graded question uses a fresh sentence; the deck’s own quotations appear '
             'only on cards, as worked examples.')


# ──────────────────────────────────────────────────────────── 1 · Verbals
def verbals():
    C, Q = [], []
    card(C, 'Verbal',
         "**A verb form doing the job of another part of speech.**"
         "\n• Three kinds: participle (adjective), gerund (noun), infinitive (noun, adjective or adverb)."
         "\n• A verbal plus its objects and modifiers is a verbal PHRASE.",
         hint='A verb in disguise.', frm='added')
    card(C, 'Verbal chart',
         "**Participle = adjective, gerund = noun, infinitive = noun, adjective or adverb.**"
         "\n• The ending alone never decides it: an -ing word can be a participle or a gerund."
         "\n• The JOB in the sentence decides it.",
         hint='Look at the job, not the ending.', frm='added')
    table(C, {'title': 'The three verbals', 'head': ['Verbal', 'Looks like', 'Does the job of', 'Example'],
              'rows': [['Participle', '-ing, -ed, -en', 'adjective', 'the barking dog'],
                       ['Gerund', '-ing', 'noun', 'Swimming is fun.'],
                       ['Infinitive', 'to + verb', 'noun, adjective or adverb', 'I want to swim.']],
              'rowHead': True,
              'note': 'Ask what the phrase is DOING in the sentence.'})
    card(C, 'Participle',
         "**A verb form used as an adjective, describing a noun or pronoun.**"
         "\n• Present participles end in -ing (spitting, clearing)."
         "\n• Past participles usually end in -ed or -en (stunned, broken).",
         hint='Participle = part verb, part adjective.', frm='added')
    card(C, 'Participial phrase',
         "**A participle with its objects and modifiers, describing one noun or pronoun.**"
         "\n• Deck example: “Clearing his throat loudly, he stepped out from behind the bookshelves.”"
         "\n• “Clearing his throat loudly” modifies he.",
         hint='Who is clearing his throat? That is the word it modifies.')
    card(C, 'What a participial phrase modifies',
         "**Ask who or what is doing the action; that noun or pronoun is the one it modifies.**"
         "\n• An introductory phrase modifies the subject right after the comma."
         "\n• Deck example: “Stunned, Jem and I looked at each other” — stunned (past participle) modifies Jem and I.",
         hint='Who was stunned?')
    card(C, 'Dangling modifier',
         "**A participial phrase with no sensible word to modify.**"
         "\n• “Running for the bus, my backpack fell open” says the backpack was running."
         "\n• Fix it by putting the real doer right after the comma.",
         hint='If the word after the comma cannot do the action, it dangles.', frm='added')
    card(C, 'Gerund',
         "**An -ing verb form used as a noun.**"
         "\n• It can be a subject, a direct object, or the object of a preposition."
         "\n• Test: replace the phrase with “it” or “something.” If the sentence still works, it is a gerund.",
         hint='If “it” fits, it is a noun.', frm='added')
    card(C, 'Gerund as subject',
         "**A gerund phrase can be the subject of the sentence.**"
         "\n• Deck example: “Sleeping on the Greenland Ice Sheet, waddling with penguins in Antarctica and cruising aboard an icebreaker … are typical days.”"
         "\n• All three gerund phrases together are the subject of “are.”",
         hint='What are typical days? The three activities.')
    card(C, 'Gerund as object of a preposition',
         "**A gerund phrase right after a preposition is that preposition's object.**"
         "\n• Deck example: “anything except fighting monsters” — fighting monsters is the object of except."
         "\n• Deck example: “In the process of gaining our rightful place” — the object of of.",
         hint='Preposition first, then the -ing phrase it governs.')
    card(C, 'Infinitive',
         "**“To” plus the base form of a verb, used as a noun, adjective or adverb.**"
         "\n• to run, to see, to have realized."
         "\n• “To” followed by a noun (to the store) is a prepositional phrase, not an infinitive.",
         hint='To + verb, never to + noun.', frm='added')
    card(C, 'Infinitive as a noun',
         "**An infinitive phrase can be a subject or a direct object.**"
         "\n• Subject: “to get his feet wet in such a temperature meant trouble.”"
         "\n• Direct object: “she tried to look down” — what did she try?",
         hint='Answers “what?” after the verb, or is the subject itself.')
    card(C, 'Infinitive as an adverb',
         "**An infinitive phrase that tells why, or modifies an adjective, is working as an adverb.**"
         "\n• “too dark to see anything” — to see anything modifies dark."
         "\n• “traveled through time to save the land” — to save the land tells why he traveled.",
         hint='Too ___ to, ___ enough to, or “in order to.”')
    card(C, 'Infinitive as an adjective',
         "**An infinitive phrase right after a noun, telling which one or what kind, is an adjective.**"
         "\n• “the best place to watch the parade” — modifies place."
         "\n• “the first student to finish” — modifies student.",
         hint='Which place? The place to watch.', frm='added')

    qq(Q, 1, "In “Shaking off the rain, the dog trotted into the kitchen,” what kind of verbal phrase is “Shaking off the rain”?",
       ['Participial phrase', 'Gerund phrase', 'Infinitive phrase', 'Prepositional phrase'], 0,
       'Is the phrase naming an activity, or describing someone?',
       ['The phrase starts with an -ing verb form, so it is a participle or a gerund.',
        'It sits before the comma and describes the subject that follows.',
        'Describing a noun is an adjective’s job.',
        'So it is a participial phrase.'],
       '**Participial phrase.** It describes the dog, which makes it an adjective, and an -ing verb used as an adjective is a participle.',
       'An -ing phrase before the comma that describes the subject is almost always a participial phrase.')
    qq(Q, 1, "In “Clutching the map in both hands, Owen led us down the wrong trail,” which word does the phrase “Clutching the map in both hands” modify?",
       ['Owen', 'map', 'trail', 'led'], 0,
       'Who is doing the clutching?',
       ['The phrase is a participial phrase, so it describes a noun or pronoun.',
        'Ask who is clutching the map.',
        'Owen is, and his name comes right after the comma.',
        'The phrase modifies Owen.'],
       '**Owen.** He is the one clutching the map, and an introductory participial phrase modifies the subject right after the comma.',
       'Map is inside the phrase, so it cannot be the word the phrase describes.')
    qq(Q, 1, "In “Baking bread on Sunday mornings is my grandfather’s favorite habit,” what kind of verbal phrase is “Baking bread on Sunday mornings”?",
       ['Gerund phrase', 'Participial phrase', 'Infinitive phrase', 'Adverb clause'], 0,
       'Try replacing the phrase with “It.”',
       ['Replace the phrase with “It”: “It is my grandfather’s favorite habit.”',
        'The sentence still works, so the phrase is acting as a noun.',
        'An -ing verb form acting as a noun is a gerund.',
        'So it is a gerund phrase, the subject of “is.”'],
       '**Gerund phrase.** It names an activity and is the subject of the verb “is,” so it is doing a noun’s job.',
       'Same -ing ending as a participle; the job decides which one it is.')
    qq(Q, 2, "In “My sister talked about joining the robotics team,” what job does the gerund phrase “joining the robotics team” do?",
       ['Object of the preposition “about”', 'Direct object of the verb “talked”', 'Subject of the sentence', 'Adjective describing the noun “sister”'], 0,
       'Look at the word right before the phrase.',
       ['The phrase comes right after the word “about.”',
        '“About” is a preposition.',
        'A noun or gerund that follows a preposition is its object.',
        'So the phrase is the object of the preposition “about.”'],
       '**Object of the preposition “about.”** “Talked” has no direct object here; the gerund phrase belongs to “about.”',
       'Preposition, then -ing phrase: object of the preposition, every time.')
    qq(Q, 2, "In “Nobody enjoys waiting in a long line at the bank,” what job does the gerund phrase “waiting in a long line at the bank” do?",
       ['Direct object of “enjoys”', 'Subject of the sentence', 'Object of a preposition', 'Adjective modifying “Nobody”'], 0,
       'Nobody enjoys what?',
       ['Find the verb: enjoys.',
        'Ask “enjoys what?”',
        'The answer is waiting in a long line at the bank.',
        'The thing that receives the action is the direct object.'],
       '**Direct object of “enjoys.”** It answers the question “enjoys what?”, which is exactly what a direct object does.',
       'The subject is Nobody; the -ing phrase comes after the verb.')
    qq(Q, 1, "In “Dad drove to the hardware store to pick up nails,” which group of words is an infinitive phrase?",
       ['to pick up nails', 'to the hardware store', 'drove to the hardware', 'the hardware store'], 0,
       'An infinitive is “to” plus a VERB.',
       ['Find every “to” in the sentence.',
        '“to the hardware store” — “to” is followed by a noun, so it is a prepositional phrase.',
        '“to pick up nails” — “to” is followed by the verb “pick.”',
        'So the infinitive phrase is “to pick up nails.”'],
       '**to pick up nails.** “To” plus a verb is an infinitive; “to” plus a noun is a prepositional phrase.',
       'Check the word right after “to”: verb or noun?')
    qq(Q, 2, "In “To finish the puzzle before dinner was our only goal,” what job does the infinitive phrase do?",
       ['Subject of “was”', 'Direct object of “was”', 'Adverb modifying “was”', 'Adjective modifying “goal”'], 0,
       'What was our only goal?',
       ['Find the verb: was.',
        'Ask who or what “was our only goal.”',
        'To finish the puzzle before dinner was.',
        'So the infinitive phrase is the subject.'],
       '**Subject of “was.”** The whole phrase names the thing that was the goal, so it is doing a noun’s job as the subject.',
       '“Was” is a linking verb, so it never takes a direct object.')
    qq(Q, 2, "In “The soup was too hot to eat right away,” what does the infinitive phrase “to eat right away” modify?",
       ['The adjective “hot”', 'The noun “soup”', 'The linking verb “was”', 'The adverb “away”'], 0,
       '“Too ___ to …”',
       ['The phrase follows “too hot.”',
        'It tells how hot: too hot to eat.',
        'A phrase that modifies an adjective is acting as an adverb.',
        'So it modifies the adjective “hot.”'],
       '**The adjective “hot.”** It explains how hot the soup was, which is an adverb’s job.',
       'Too ___ to and ___ enough to almost always mean an adverb infinitive.')
    qq(Q, 2, "In “Maya woke early to catch the sunrise,” what is the infinitive phrase “to catch the sunrise” doing?",
       ['Adverb modifying “woke”', 'Adjective modifying “Maya”', 'Noun, the direct object', 'Adjective modifying “early”'], 0,
       'Why did she wake early?',
       ['Ask why Maya woke early.',
        'To catch the sunrise: the phrase gives a reason.',
        'Telling why is an adverb’s job, and it explains the verb.',
        'So it is an adverb modifying “woke.”'],
       '**Adverb modifying “woke.”** It tells WHY she woke, and reasons attach to the verb.',
       'You could add “in order”: woke early in order to catch the sunrise.')
    qq(Q, 2, "In “The best place to watch the parade is the library steps,” what job does “to watch the parade” do?",
       ['Adjective modifying “place”', 'Adverb modifying the verb “is”', 'Noun, the subject of “is”', 'Noun, the direct object'], 0,
       'Which place?',
       ['The phrase comes right after the noun “place.”',
        'Ask which place: the place to watch the parade.',
        'Telling which one is an adjective’s job.',
        'So it is an adjective modifying “place.”'],
       '**Adjective modifying “place.”** It narrows down which place, and the subject is “place,” not the infinitive.',
       'An infinitive right after a noun that tells which one is an adjective.')
    qq(Q, 2, "In “Exhausted by the long hike, the campers fell asleep early,” what is “Exhausted by the long hike”?",
       ['A past participial phrase modifying “campers”', 'A past participial phrase modifying “hike”',
        'A gerund phrase acting as the subject', 'An infinitive phrase modifying “fell”'], 0,
       'Who was exhausted?',
       ['“Exhausted” is a past participle (-ed).',
        'Ask who was exhausted: the campers.',
        'The phrase sits before the comma, describing the subject.',
        'So it is a past participial phrase modifying “campers.”'],
       '**A past participial phrase modifying “campers.”** The campers were exhausted, and the hike is only inside the phrase.',
       'The noun inside a phrase is never the word the phrase modifies.')
    qq(Q, 3, "In which sentence is the -ing phrase a GERUND rather than a participle?",
       ['Painting the fence took the whole afternoon.', 'Painting the fence, Leo got paint on his shoes.',
        'The girl painting the fence is my cousin.', 'Leo, painting the fence, whistled a tune.'], 0,
       'Which one names an activity that does something?',
       ['Try replacing each -ing phrase with “It.”',
        '“It took the whole afternoon” works: the phrase is the subject, a noun.',
        'In the other three the phrase describes Leo or the girl, an adjective’s job.',
        'So the gerund is in “Painting the fence took the whole afternoon.”'],
       '**Painting the fence took the whole afternoon.** There the phrase is the subject of “took,” a noun; elsewhere it describes a person.',
       'Same words, different jobs. The job decides.')
    qq(Q, 3, "Which sentence has a dangling modifier?",
       ['Running for the bus, my backpack fell open.', 'Running for the bus, I felt my backpack open.',
        'My backpack fell open as I ran for the bus.', 'I was running for the bus when it fell open.'], 0,
       'Who is running in each one?',
       ['An introductory participial phrase modifies the word right after the comma.',
        'In the first, that word is “backpack.”',
        'A backpack cannot run for a bus.',
        'So “Running for the bus, my backpack fell open” dangles.'],
       '**Running for the bus, my backpack fell open.** It says the backpack was running; the real runner never appears after the comma.',
       'Fix it by putting the person right after the comma.')
    qq(Q, 3, "In “Hoping to win the science fair, Priya tested her model bridge all weekend,” what is “to win the science fair” doing?",
       ['A noun, the object of “Hoping”', 'An adverb modifying “tested”',
        'An adjective modifying “Priya”', 'An adjective modifying “bridge”'], 0,
       'Hoping what?',
       ['“Hoping to win the science fair” is a participial phrase modifying Priya.',
        'Inside it, ask: hoping what?',
        'To win the science fair: the infinitive answers “what?”',
        'So it is a noun, the object of the participle “Hoping.”'],
       '**A noun, the object of “Hoping.”** A verbal can take its own object, and here that object is an infinitive phrase.',
       'Phrases nest. Work outside in: the big phrase first, then what is inside it.')
    qq(Q, 3, "In “Hiking the canyon, swimming in the creek, and camping under the stars made the trip unforgettable,” what job do the three -ing phrases do?",
       ['Together they are the subject', 'They modify the noun “trip”',
        'They are the direct object', 'They modify the noun “stars”'], 0,
       'What made the trip unforgettable?',
       ['Find the verb: made.',
        'Ask what made the trip unforgettable.',
        'Hiking, swimming and camping did: all three phrases.',
        'They are gerund phrases working together as the subject.'],
       '**Together they are the subject.** Three gerund phrases joined by commas and “and” form a compound subject of “made.”',
       'A list of activities before the verb is a compound subject.')
    qq(Q, 1, "A participle always does the job of which part of speech?",
       ['Adjective', 'Noun', 'Adverb', 'Preposition'], 0,
       'It describes.',
       ['A participle is a verb form.',
        'In a sentence it describes a noun or pronoun.',
        'Describing a noun is what adjectives do.',
        'So a participle works as an adjective.'],
       '**Adjective.** A participle looks like a verb but describes a noun or pronoun, which is an adjective’s job.',
       'Gerunds are nouns; infinitives can be three things.')
    qq(Q, 1, "Which verbal is ALWAYS used as a noun?",
       ['Gerund', 'Participle', 'Infinitive', 'Appositive'], 0,
       'Infinitives can do three jobs.',
       ['A participle is always an adjective.',
        'An infinitive can be a noun, an adjective or an adverb.',
        'An appositive is not a verbal at all.',
        'Only the gerund is always a noun.'],
       '**Gerund.** An -ing verb used as a noun; the infinitive can be a noun too, but not always.',
       'Gerund and noun: the one-job verbal.')
    qq(Q, 2, "In “Grinning at the crowd, the drummer counted off the first song,” which word does the participial phrase modify?",
       ['drummer', 'crowd', 'song', 'counted'], 0,
       'Who is grinning?',
       ['The phrase is “Grinning at the crowd.”',
        'Ask who is grinning.',
        'The drummer, named right after the comma.',
        'So it modifies “drummer.”'],
       '**drummer.** The drummer is the one grinning; the crowd is only inside the phrase.',
       'Verbals modify nouns or pronouns, never a verb, when they are participles.')

    ship(C, Q, 'unit-eng-gram-verbals', 'Grammar Test · 1 Verbals: Participles, Gerunds and Infinitives',
         'content/eng-grammar-verbals.json',
         'The three verbals the grammar test practice deck asks about most: participles and participial phrases, '
         'gerunds and gerund phrases, and infinitives and infinitive phrases, and how to say what each one is doing '
         'or modifying in a sentence.',
         'Over half the practice deck asks the same thing: find the verbal phrase and say what it modifies or what '
         'job it does. Knowing the three jobs turns that into a short checklist.',
         [('Identify a participle, gerund or infinitive phrase in a sentence', 'source'),
          ('Say which word a participial phrase modifies', 'source'),
          ('Name a gerund or infinitive phrase’s job: subject, direct object or object of a preposition', 'source'),
          ('Tell an adverb infinitive from an adjective infinitive', 'source'),
          ('Spot a dangling modifier', 'added')],
         'Built from the class’s grammar test practice deck, whose answers are in its speaker notes. The deck '
         'has no definitions, so the rule cards are ours. Three of the deck’s verbal answers look off and are '
         'graded nowhere here: “by drinking from the cup of bitterness and hatred” is keyed as a direct object, '
         'but a gerund after “by” is the object of the preposition (the deck keys “gaining our rightful place” '
         'and “fighting monsters” that way); the electric-shock item is keyed both “adverb infinitive -> electric '
         'shock” and “adjective -> electric shock” on two slides, and an adverb cannot modify a noun; and the '
         'Hunger Games item keys only one phrase, though “landing on my back” is a second participial phrase '
         'modifying “I.” Worth asking her teacher which answers she expects.' + NOTE_TAIL,
         ('For each card, say what the phrase is DOING before you flip it. Then a round of 10.', 15))


# ──────────────────────────────────────────────── 2 · Clauses and appositives
def clauses():
    C, Q = [], []
    card(C, 'Clause or phrase',
         "**A clause has its own subject and verb; a phrase does not.**"
         "\n• An independent clause can stand alone as a sentence."
         "\n• A dependent clause cannot.",
         hint='Subject + verb = clause.', frm='added')
    card(C, 'Adjective clause',
         "**A dependent clause that modifies a noun or pronoun.**"
         "\n• It usually begins with who, whom, whose, which or that."
         "\n• It usually comes right after the noun it modifies.",
         hint='Which one? What kind? Answered by a whole clause.', frm='added')
    card(C, 'Who, whom, whose',
         "**Who is a subject, whom is an object, whose shows ownership.**"
         "\n• the student who won (who won)"
         "\n• the student whom we chose (we chose whom)"
         "\n• the dog whose collar jingles",
         hint='Who = he, whom = him.', frm='added')
    card(C, 'Essential clause',
         "**An adjective clause you need in order to know which one is meant. No commas.**"
         "\n• Also called restrictive (the deck writes ER)."
         "\n• Deck example: “a fellow Pikachu that is in a weakened state” — which Pikachu? the weakened one.",
         hint='Needed to identify = no commas.')
    card(C, 'Nonessential clause',
         "**An adjective clause that adds extra information. Set off with commas.**"
         "\n• Also called nonrestrictive (the deck writes NR)."
         "\n• Deck example: “Atticus, whose collar seemed to worry him” modifies Atticus.",
         hint='Extra = commas.')
    card(C, 'The remove-it test',
         "**Cover the clause. If you still know exactly who or what is meant, it is nonessential.**"
         "\n• “My brother, who lives in Denver, is a pilot” — one brother; the clause is extra."
         "\n• “My brother who lives in Denver is a pilot” — more than one brother; the clause picks him out.",
         hint='Commas change the meaning.', frm='added')
    table(C, {'title': 'Essential or nonessential', 'head': ['', 'Essential', 'Nonessential'],
              'rows': [['Commas?', 'No', 'Yes, on both sides'],
                       ['Can you remove it?', 'No, the meaning changes', 'Yes, it is extra'],
                       ['Usual words', 'that, who', 'which, who'],
                       ['Clause example', 'the bike that I borrowed', 'Ana, who plays chess,'],
                       ['Appositive example', 'my cousin Ana', 'Ana, my cousin,']],
              'rowHead': True})
    card(C, 'Appositive',
         "**A noun or noun phrase placed beside another noun to rename it.**"
         "\n• Deck example: “a sly-looking little man with side whiskers, a solicitor in a very small way of business”"
         "\n• “a solicitor …” renames man: a nonessential appositive (the deck writes N.A).",
         hint='A second name for the same thing.')
    card(C, 'Essential appositive',
         "**An appositive needed to identify which one. No commas.**"
         "\n• Deck example: “My friend Max, who is running for mayor, is only 4 feet tall.”"
         "\n• “Max” is essential (which friend?), and the who-clause is nonessential.",
         hint='Which friend? Max. No commas.')
    card(C, '“Which” pointing at a whole idea',
         "**Sometimes “which” refers back to a whole action, not one noun.**"
         "\n• Deck example: “Your son was quoting Cornelius Nepos …, which shows that he's quite advanced for his age.”"
         "\n• What shows he is advanced? The quoting.",
         hint='Ask what the “which” clause is about.')
    card(C, 'Adverb clause',
         "**A dependent clause that modifies a verb, adjective or adverb.**"
         "\n• It begins with a subordinating conjunction: because, when, if, although, after, where."
         "\n• It tells why, when, where, how or under what condition.",
         hint='Because, when, if, after, where…', frm='added')
    card(C, '“Where” clauses: adjective or adverb',
         "**After a noun, a “where” clause is an adjective clause; after a verb, it is usually an adverb clause.**"
         "\n• “the lake where the monster lives” — modifies lake (adjective)."
         "\n• “I went fishing where the monster lives” — tells where I went (adverb)."
         "\n• The deck’s model answer counts the second kind as an adjective clause; ask which your teacher wants.",
         hint='Is there a noun right before “where”?', frm='added')
    card(C, 'Noun clause',
         "**A dependent clause that does a noun's job, such as the direct object.**"
         "\n• “She realized that the bridge was out” — realized what? that the bridge was out."
         "\n• A “that” clause right after a verb like realized, knew or said is usually a noun clause, not an adjective clause.",
         hint='Answers “what?” after the verb.', frm='added')

    qq(Q, 1, "In “The bike that I borrowed has a flat tire,” which word begins the adjective clause?",
       ['that', 'bike', 'borrowed', 'has'], 0,
       'Look for a relative pronoun.',
       ['Find the clause with its own subject and verb: I borrowed.',
        'It is introduced by the relative pronoun right before it.',
        'That word is “that.”',
        'The clause “that I borrowed” modifies bike.'],
       '**that.** Relative pronouns (who, whom, whose, which, that) open adjective clauses, and “that I borrowed” tells which bike.',
       'The clause comes right after the noun it describes.')
    qq(Q, 2, "In “The coach handed the trophy to Jordan, whose free throw won the game,” which word does the adjective clause modify?",
       ['Jordan', 'trophy', 'coach', 'game'], 0,
       'Whose free throw?',
       ['The clause is “whose free throw won the game.”',
        'It sits right after Jordan.',
        'Ask whose free throw: Jordan’s.',
        'So it modifies Jordan.'],
       '**Jordan.** It was Jordan’s free throw, and an adjective clause usually modifies the noun right before it.',
       '“Whose” shows ownership; ask who owns the thing.')
    qq(Q, 2, "Which sentence punctuates its nonessential clause correctly?",
       ['Mount Everest, which sits on the Nepal border, is the tallest mountain.',
        'Mount Everest which sits on the Nepal border, is the tallest mountain.',
        'Mount Everest, which sits on the Nepal border is the tallest mountain.',
        'Mount Everest which sits on the Nepal border is the tallest mountain.'], 0,
       'There is only one Mount Everest.',
       ['There is only one Mount Everest, so the clause does not tell which one.',
        'That makes the clause nonessential.',
        'A nonessential clause in the middle needs a comma on BOTH sides.',
        'Only the first version has both commas.'],
       '**Mount Everest, which sits on the Nepal border, is the tallest mountain.** A nonessential clause is set off on both sides.',
       'One comma is the most common mistake: commas come in pairs here.')
    qq(Q, 2, "Is the clause in “Students who finish early may read quietly” essential or nonessential?",
       ['Essential, so it takes no commas', 'Nonessential, so it needs commas',
        'Essential, but it still needs commas', 'Nonessential, so it takes no commas'], 0,
       'Cover the clause. Do you still know which students?',
       ['Cover the clause: “Students may read quietly.”',
        'That changes the meaning: now all students may read.',
        'The clause is needed to say WHICH students.',
        'So it is essential and takes no commas.'],
       '**Essential, so it takes no commas.** Only the students who finish early may read, so removing the clause changes the meaning.',
       'Needed to identify means no commas.')
    qq(Q, 3, "Which sentence tells you the speaker has more than one brother?",
       ['My brother who lives in Denver is a pilot.', 'My brother, who lives in Denver, is a pilot.',
        'My brother, a pilot, lives out in Denver.', 'My only brother lives in Denver as a pilot.'], 0,
       'Which version uses the clause to pick one brother out?',
       ['Commas around a clause mean it is extra information.',
        'No commas mean the clause is needed to say which one.',
        'You only need to say which brother if there is more than one.',
        'So “My brother who lives in Denver is a pilot” means more than one brother.'],
       '**My brother who lives in Denver is a pilot.** With no commas the clause is essential: it picks out one brother from several.',
       'Commas are not decoration; they change the meaning.')
    qq(Q, 1, "In “Our neighbor, a retired firefighter, fixed the fence,” what is “a retired firefighter”?",
       ['A nonessential appositive renaming “neighbor”', 'An essential appositive renaming “neighbor”',
        'An adjective clause modifying “neighbor”', 'A participial phrase modifying “fence”'], 0,
       'Does it have its own verb?',
       ['The words have no subject and verb, so it is not a clause.',
        'It is a noun phrase sitting beside “neighbor,” renaming it.',
        'It is set off with commas and adds extra information.',
        'So it is a nonessential appositive.'],
       '**A nonessential appositive renaming “neighbor.”** It is a noun phrase giving a second name, set off by commas because it is extra.',
       'Appositive = noun beside noun. Clause = subject and verb.')
    qq(Q, 2, "Which sentence uses an ESSENTIAL appositive?",
       ['The poet Langston Hughes wrote about Harlem.', 'Langston Hughes, a poet, wrote about Harlem.',
        'Langston Hughes, who was a poet, loved jazz.', 'Harlem, a part of New York, inspired him.'], 0,
       'Which appositive has no commas because it is needed?',
       ['An essential appositive identifies which one and takes no commas.',
        '“The poet” could be any poet; “Langston Hughes” tells which.',
        'The other appositives are set off with commas, and one option is a clause.',
        'So “The poet Langston Hughes wrote about Harlem” is the essential one.'],
       '**The poet Langston Hughes wrote about Harlem.** Without the name you would not know which poet, so no commas.',
       'The same pattern as “my friend Max.”')
    qq(Q, 3, "In “We pitched our tent in a clearing where the ground was flat,” what is “where the ground was flat”?",
       ['An adjective clause modifying “clearing”', 'An appositive renaming “clearing”',
        'A noun clause, the object of “in”', 'An adjective clause modifying the noun “tent”'], 0,
       'Which clearing?',
       ['The clause has its own subject and verb: ground was.',
        'It comes right after the noun “clearing.”',
        'It tells which clearing: the one where the ground was flat.',
        'So it is an adjective clause modifying “clearing.”'],
       '**An adjective clause modifying “clearing.”** A “where” clause right after a place noun tells which place.',
       'Noun right before “where”: adjective clause.')
    qq(Q, 2, "Which word correctly completes the sentence? “The student ___ won the spelling bee will read the announcements.”",
       ['who', 'which', 'whose', 'whom'], 0,
       'The blank is the subject of “won.”',
       ['The clause is “___ won the spelling bee.”',
        'The blank is the subject of “won,” and it refers to a person.',
        '“Whom” is for objects, “which” is for things, “whose” shows ownership.',
        'So the answer is “who.”'],
       '**who.** It is the subject of “won” and it refers to a person.',
       'Swap in he or him: he won, so who.')
    qq(Q, 2, "Which word correctly completes the sentence? “The dog ___ collar jingles lives next door.”",
       ['whose', 'who', 'which', 'that'], 0,
       'The collar belongs to the dog.',
       ['The clause tells something about the dog’s collar.',
        'The collar belongs to the dog, so the clause shows ownership.',
        'Ownership is shown with “whose.”',
        'So the answer is “whose.”'],
       '**whose.** It shows the collar belongs to the dog; who, which and that cannot show ownership.',
       '“Whose” works for animals and things as well as people.')
    qq(Q, 3, "Which sentence has a comma error with its appositive, if the speaker has only one best friend?",
       ['My best friend, Ellie plays the cello.', 'Ellie, my best friend, plays the cello.',
        'I listen when Ellie plays the cello.', 'Ellie plays the cello, my favorite one.'], 0,
       'A nonessential appositive in the middle needs two commas.',
       ['With one best friend, “Ellie” just renames her, so it is nonessential.',
        'A nonessential appositive in the middle of a sentence needs a comma on both sides.',
        '“My best friend, Ellie plays the cello” has only one.',
        'That is the comma error.'],
       '**My best friend, Ellie plays the cello.** The closing comma after Ellie is missing, so “Ellie plays” reads as the subject and verb.',
       'Opening comma, closing comma: they travel as a pair.')
    qq(Q, 3, "Which sentence contains BOTH an essential appositive and a nonessential adjective clause?",
       ['My cousin Theo, who builds model rockets, launched one at the park.',
        'Theo, my cousin, launched a model rocket that he built by himself.',
        'My cousin Theo launched the model rocket that he built by himself.',
        'Theo, my cousin, who builds model rockets, launched one today.'], 0,
       'Essential appositive: no commas. Nonessential clause: commas.',
       ['“My cousin Theo” has no commas, so Theo is an essential appositive.',
        '“who builds model rockets” is set off by commas, so it is a nonessential clause.',
        'The other sentences pair a nonessential appositive or an essential clause.',
        'So the first sentence has both.'],
       '**My cousin Theo, who builds model rockets, launched one at the park.** Theo picks out which cousin, and the who-clause adds extra detail.',
       'This is the same shape as a write-a-sentence task: check each part on its own.')
    qq(Q, 3, "Which sentence contains BOTH an infinitive phrase and an adjective clause?",
       ['We hoped to find a campsite that had a view of the lake.',
        'Camping near the lake that night, we watched the sunset.',
        'We camped beside the lake that our uncle recommended.',
        'We wanted a campsite with a view of the whole lake.'], 0,
       'Look for to + verb, and for a clause after a noun.',
       ['“to find a campsite” is to + verb: an infinitive phrase.',
        '“that had a view of the lake” has its own verb and modifies campsite: an adjective clause.',
        'The other sentences have a participle, only a clause, or neither.',
        'So the first sentence has both.'],
       '**We hoped to find a campsite that had a view of the lake.** It has the infinitive phrase and the adjective clause modifying campsite.',
       'Find each requirement separately before you choose.')
    qq(Q, 1, "What sets off a nonessential clause or appositive from the rest of the sentence?",
       ['Commas', 'Semicolons', 'Quotation marks', 'Nothing at all'], 0,
       'Extra information gets a pair of these.',
       ['Nonessential means the words are extra information.',
        'Extra information is set off so the reader can skip it.',
        'The punctuation used is a pair of commas.',
        'So the answer is commas.'],
       '**Commas.** A nonessential clause or appositive is set off with commas; an essential one takes none.',
       'In the middle of a sentence the commas come in pairs.')
    qq(Q, 2, "In “Leo finished his homework before dinner, which surprised his parents,” what does the “which” clause refer to?",
       ['Leo finishing his homework early', 'Just “dinner,” the nearest noun',
        'Just “homework,” the object', 'Just “parents,” the ones surprised'], 0,
       'What surprised his parents?',
       ['Ask what surprised his parents.',
        'Dinner did not surprise them, and neither did the homework itself.',
        'What surprised them was that Leo finished it before dinner.',
        'So the clause refers to the whole action.'],
       '**Leo finishing his homework early.** Here “which” points back at the whole idea, not at the nearest noun.',
       'The deck’s Monte Cristo item works the same way: the quoting is what shows he is advanced.')
    qq(Q, 2, "In “The museum, which opened last spring, has a dinosaur skeleton,” why is the clause set off with commas?",
       ['It adds extra information', 'It tells which museum is meant',
        'It is a noun clause', 'It begins with a verb'], 0,
       'Cover the clause.',
       ['Cover the clause: “The museum has a dinosaur skeleton.”',
        'You still know which museum is meant.',
        'So the clause only adds extra information.',
        'Extra information is nonessential and takes commas.'],
       '**It adds extra information.** The clause is nonessential: the sentence still identifies the museum without it.',
       '“Which” with commas is the usual nonessential pattern.')

    ship(C, Q, 'unit-eng-gram-clauses', 'Grammar Test · 2 Clauses and Appositives',
         'content/eng-grammar-clauses.json',
         'Adjective clauses and appositives from the grammar test practice deck: what they modify or rename, '
         'and whether they are essential (no commas) or nonessential (commas). Also adverb and noun clauses, '
         'so a clause can be told apart from the adjective kind.',
         'The deck asks you to label clauses as essential or nonessential and to write sentences with a '
         'particular appositive and clause. The commas are what change, and they change the meaning.',
         [('Find an adjective clause and the word it modifies', 'source'),
          ('Tell essential from nonessential clauses and appositives, and punctuate each', 'source'),
          ('Choose who, whom, whose, which or that', 'added'),
          ('Tell an adjective clause from an adverb or noun clause', 'added')],
         'Built from the class’s grammar test practice deck (answers in its speaker notes); the rule cards are '
         'ours. Two of the deck’s answers disagree with how these are usually labelled, so they are taught on '
         'cards and graded nowhere: the model sentence “I wanted to go fishing where the … monster was rumored '
         'to be” is given as an infinitive plus an ADJECTIVE clause, but a “where” clause after a verb, with no '
         'noun to modify, is usually called an adverb clause; and in the Animal Farm item, “that Animal Farm '
         'would need a broker and that the commissions would be worth having” is keyed as essential clauses '
         'modifying “anyone,” though they read as noun clauses, the objects of “realized.” Worth asking her '
         'teacher.' + NOTE_TAIL,
         ('Cover each clause in your head and ask: do I still know which one? Then a round of 10.', 15))


# ──────────────────────────────────────────────────────────── 3 · Commas
def commas():
    C, Q = [], []
    card(C, 'Commas in a series',
         "**Use commas between three or more items in a list.**"
         "\n• Items can be words, phrases or clauses: “for truth, for freedom, for little bunnies.”"
         "\n• The comma before “and” is standard in most school writing.",
         hint='List of three or more = commas.', frm='added')
    card(C, 'Coordinate adjectives',
         "**Put a comma between two adjectives that each describe the noun on their own.**"
         "\n• Test: swap their order or put “and” between them. If it still sounds right, use a comma."
         "\n• Deck example: “O the beautiful, fiery snow!”",
         hint='“Beautiful and fiery” works, so comma.')
    card(C, 'Cumulative adjectives',
         "**No comma when the adjectives build on each other in a fixed order.**"
         "\n• “three small puppies,” “an old stone bridge,” “her new winter boots.”"
         "\n• “Stone and old bridge” sounds wrong, so no comma.",
         hint='If “and” sounds wrong, no comma.', frm='added')
    card(C, 'Comma before a coordinating conjunction',
         "**Use a comma before for, and, nor, but, or, yet, so when it joins two complete sentences.**"
         "\n• Deck example: “I'm sure you've heard of me, for I'm none other than Rigby Skeet.”"
         "\n• Here “for” means “because,” joining two complete thoughts.",
         hint='FANBOYS + a full sentence on each side = comma.')
    card(C, 'No comma before a second verb',
         "**Do not put a comma before “and” when it only joins two verbs with the same subject.**"
         "\n• “Aiden grabbed his helmet and raced out” — one subject, two verbs, no comma."
         "\n• “Aiden grabbed his helmet, and he raced out” — two full sentences, comma.",
         hint='Is there a new subject after “and”?', frm='added')
    card(C, 'Direct address',
         "**Set off the name of the person being spoken to.**"
         "\n• Deck example: “Stand up, Peter!”"
         "\n• In the middle of a sentence it needs a comma on both sides: “Yes, Mom, I fed the cat.”",
         hint='Talking TO someone? Commas around the name.')
    card(C, 'Mild interjections',
         "**Put a comma after a mild interjection at the start of a sentence.**"
         "\n• Well, Oh, Yes, No, See: “See, the fire has reached the great bird's nest!”"
         "\n• A strong interjection can take an exclamation point instead.",
         hint='A little word of feeling, then a comma.')
    card(C, 'Repeated words',
         "**Separate a word repeated for emphasis with a comma.**"
         "\n• Deck example: “O look, look!”"
         "\n• The old-fashioned “O” used when calling out takes no comma; “Oh” does.",
         hint='look, look')
    card(C, 'Introductory phrases and clauses',
         "**Put a comma after an introductory participial phrase, a long prepositional phrase, or an adverb clause.**"
         "\n• “Clearing his throat loudly, he stepped out.”"
         "\n• “Because the bus was late, we missed the bell.”",
         hint='Intro done? Comma, then the subject.')
    card(C, 'Appositives and nonessential clauses',
         "**Set off extra information with commas on both sides.**"
         "\n• Deck example: “Rigby Skeet, free agent of the Royal Guard, sword for hire, the man for whom no job is too small!”"
         "\n• Three appositives in a row, each renaming Rigby Skeet.",
         hint='Extra = commas.')
    card(C, 'The Heidi line, punctuated',
         "**“O look, look! the high rock up there is red with flame! O the beautiful, fiery snow! Stand up, Peter! See, the fire has reached the great bird's nest!”**"
         "\n• look, look = repeated word; beautiful, fiery = coordinate adjectives"
         "\n• Stand up, Peter = direct address; See, = interjection",
         hint='Four different comma rules in one passage.')
    card(C, 'Comma rule chart',
         "**Series, coordinate adjectives, before FANBOYS, direct address, interjections, introductions, and extra information.**"
         "\n• Each comma should have a rule you can name.",
         hint='Name the rule before you place the comma.', frm='added')
    table(C, {'title': 'Comma rules', 'head': ['Rule', 'Example'],
              'rows': [['Series', 'red, white, and blue'],
                       ['Coordinate adjectives', 'a long, bumpy ride'],
                       ['Before FANBOYS joining two sentences', 'It rained, so we stayed in.'],
                       ['Direct address', 'Thanks, Sam, for the help.'],
                       ['Mild interjection', 'Well, that was close.'],
                       ['Introductory element', 'After lunch, we left.'],
                       ['Extra information', 'Ana, my cousin, sings.']],
              'rowHead': True})

    qq(Q, 1, "Which sentence punctuates the direct address correctly?",
       ['Hand me the flashlight, Jonah, before it dies.', 'Hand me the flashlight Jonah, before it dies.',
        'Hand me the flashlight, Jonah before it dies.', 'Hand me, the flashlight Jonah before it dies.'], 0,
       'A name in the middle needs two commas.',
       ['The speaker is talking to Jonah, so his name is direct address.',
        'His name sits in the middle of the sentence.',
        'Direct address in the middle needs a comma on both sides.',
        'Only the first version has both.'],
       '**Hand me the flashlight, Jonah, before it dies.** The name of the person spoken to is set off on both sides.',
       'Like the deck’s “Stand up, Peter!”')
    qq(Q, 2, "Which sentence needs a comma between its two adjectives?",
       ['We hiked through a dark gloomy forest.', 'She wore her new winter coat today.',
        'He ordered two large pizzas for us.', 'They live in a small brick house.'], 0,
       'Try putting “and” between the adjectives.',
       ['Put “and” between each pair of adjectives.',
        '“dark and gloomy forest” sounds right.',
        '“new and winter coat,” “two and large,” “small and brick” sound wrong.',
        'So only “dark gloomy” are coordinate and need a comma.'],
       '**We hiked through a dark gloomy forest.** Dark and gloomy each describe the forest on their own, so it should read “dark, gloomy forest.”',
       'If “and” fits and the order can swap, use a comma.')
    qq(Q, 2, "Why does “Our long, bumpy ride ended at noon” have a comma after “long”?",
       ['They are coordinate adjectives', 'Every pair of adjectives takes one',
        'It ends an introductory phrase', 'It joins two independent clauses'], 0,
       'Long and bumpy ride?',
       ['“long and bumpy ride” sounds right.',
        '“bumpy, long ride” also works.',
        'So the two adjectives each describe the ride on their own.',
        'That makes them coordinate adjectives, which take a comma.'],
       '**They are coordinate adjectives.** You could write “long and bumpy,” so a comma goes between them; not every pair qualifies.',
       'Cumulative adjectives (two large pizzas) take no comma.')
    qq(Q, 2, "Which sentence uses a comma correctly with a coordinating conjunction?",
       ['The storm knocked out the power, so we played cards by candlelight.',
        'The storm knocked out the power so, we played cards by candlelight.',
        'The storm knocked out the power and, we played cards by candlelight.',
        'We lit some candles, and played cards until the power came back.'], 0,
       'Is there a full sentence on both sides of the conjunction?',
       ['A comma goes BEFORE the conjunction, not after it.',
        'It is needed only when a full sentence sits on each side.',
        '“The storm knocked out the power” and “we played cards by candlelight” are both full sentences.',
        'So the first version is correct.'],
       '**The storm knocked out the power, so we played cards by candlelight.** Comma, then the conjunction, joining two complete sentences.',
       'The candles sentence has one subject and two verbs, so it takes no comma.')
    qq(Q, 3, "Which sentence needs a comma before “for,” because “for” joins two complete thoughts?",
       ['The farmer smiled for the rain had come.', 'The farmer waited all summer for rain.',
        'The farmer thanked us for the seeds.', 'The farmer built a barrel for the rain.'], 0,
       'Can you swap “for” with “because”?',
       ['Try replacing “for” with “because” in each sentence.',
        '“The farmer smiled because the rain had come” makes sense.',
        'In the others, “for” is a preposition before a noun.',
        'So “The farmer smiled, for the rain had come” needs the comma.'],
       '**The farmer smiled for the rain had come.** “For” means “because” there and joins two complete sentences, so it needs a comma before it.',
       'The deck’s Rigby line uses the same rule: “heard of me, for I’m none other…”')
    qq(Q, 2, "Which sentence punctuates the mild interjection correctly?",
       ['Well, I suppose we could try again tomorrow.', 'Well I suppose, we could try again tomorrow.',
        'Well I suppose we could try again, tomorrow.', 'Well; I suppose we could try again tomorrow.'], 0,
       'The interjection is the first word.',
       ['“Well” at the start shows a mild feeling: it is an interjection.',
        'A mild interjection is followed by a comma.',
        'A semicolon is wrong because “Well” is not a sentence.',
        'So the first version is correct.'],
       '**Well, I suppose we could try again tomorrow.** A comma comes right after the mild interjection.',
       'Like the deck’s “See, the fire has reached…”')
    qq(Q, 2, "Which sentence punctuates the series correctly?",
       ['She practiced in the morning, at lunch, and after dinner.',
        'She practiced in the morning at lunch, and after dinner.',
        'She practiced, in the morning, at lunch and after dinner.',
        'She practiced in the morning, at lunch and, after dinner.'], 0,
       'Three phrases in a list.',
       ['The list is “in the morning,” “at lunch” and “after dinner.”',
        'Items in a series are separated by commas.',
        'The comma goes before “and,” never after it.',
        'So the first version is correct.'],
       '**She practiced in the morning, at lunch, and after dinner.** Commas separate the three phrases in the series.',
       'A series can be made of phrases, not only single words.')
    qq(Q, 2, "Which sentence punctuates its appositive correctly?",
       ['Our captain, a seventh grader, called the play.', 'Our captain a seventh grader, called the play.',
        'Our captain, a seventh grader called the play.', 'Our captain a seventh grader called, the play.'], 0,
       'The appositive is extra: two commas.',
       ['“a seventh grader” renames “captain.”',
        'There is only one captain, so it is extra information.',
        'Extra information in the middle needs commas on both sides.',
        'So the first version is correct.'],
       '**Our captain, a seventh grader, called the play.** A nonessential appositive is set off on both sides.',
       'Read it without the appositive: “Our captain called the play.”')
    qq(Q, 3, "Which sentence correctly places the comma after its introductory phrase?",
       ['Grinning from ear to ear, the winner held up her ribbon.',
        'Grinning from ear to ear the winner, held up her ribbon.',
        'Grinning, from ear to ear the winner held up her ribbon.',
        'Grinning from ear to ear the winner held up, her ribbon.'], 0,
       'Where does the introductory phrase end?',
       ['The introductory participial phrase is “Grinning from ear to ear.”',
        'The comma goes where the phrase ends.',
        'Then comes the subject, “the winner.”',
        'So the first version is correct.'],
       '**Grinning from ear to ear, the winner held up her ribbon.** The comma marks the end of the introductory phrase, right before the subject.',
       'Never put a comma between a subject and its verb.')
    qq(Q, 3, "Which phrase is punctuated correctly?",
       ['a cold, rainy afternoon', 'an old, stone bridge', 'three, small puppies', 'her new, winter boots'], 0,
       'Test each with “and.”',
       ['Put “and” between each pair of adjectives.',
        '“cold and rainy afternoon” sounds right.',
        '“old and stone,” “three and small” and “new and winter” sound wrong.',
        'So only “a cold, rainy afternoon” earns its comma.'],
       '**a cold, rainy afternoon.** Cold and rainy are coordinate; the others are cumulative adjectives, which take no comma.',
       'Numbers, materials and “kind” words (winter boots) are usually cumulative.')
    qq(Q, 2, "In “Yes, Mom, I already fed the cat,” what does the comma after “Mom” do?",
       ['It closes off the direct address', 'It separates items in a series',
        'It joins two independent clauses', 'It follows an introductory clause'], 0,
       'Who is being spoken to?',
       ['The speaker is talking to Mom.',
        'A name used to speak to someone is direct address.',
        'Direct address in the middle is set off on both sides.',
        'So the comma after “Mom” closes it off.'],
       '**It closes off the direct address.** “Mom” is the person spoken to, so it is set off on both sides.',
       'The comma after “Yes” is for the interjection.')
    qq(Q, 3, "Which version punctuates this correctly: “Oh Grandpa the old wooden bridge creaked groaned and finally gave way”?",
       ['Oh, Grandpa, the old wooden bridge creaked, groaned, and finally gave way.',
        'Oh, Grandpa, the old, wooden bridge creaked, groaned, and finally gave way.',
        'Oh Grandpa, the old wooden bridge creaked, groaned, and finally gave way.',
        'Oh, Grandpa the old wooden bridge creaked groaned and finally gave way.'], 0,
       'Interjection, direct address, a series of verbs, and two adjectives to test.',
       ['“Oh” is a mild interjection and “Grandpa” is direct address: a comma after each.',
        '“creaked, groaned, and finally gave way” is a series: commas between.',
        '“old and wooden bridge” sounds wrong, so “old wooden” takes no comma.',
        'So the first version is correct.'],
       '**Oh, Grandpa, the old wooden bridge creaked, groaned, and finally gave way.** Each comma follows a named rule, and “old wooden” is cumulative.',
       'Name the rule for every comma; a comma without a rule is usually a mistake.')
    qq(Q, 1, "Which sentence punctuates a word repeated for emphasis correctly?",
       ['Hurry, hurry! The bus is leaving.', 'Hurry hurry! The bus, is leaving.',
        'Hurry hurry, the bus is leaving!', 'Hurry; hurry! The bus is leaving.'], 0,
       'Separate the two copies of the word.',
       ['The word “hurry” is repeated for emphasis.',
        'A repeated word is separated by a comma.',
        'No comma belongs between “bus” and “is.”',
        'So the first version is correct.'],
       '**Hurry, hurry! The bus is leaving.** A comma separates the repeated word, like the deck’s “look, look!”',
       'Never put a comma between a subject and its verb.')
    qq(Q, 2, "Which sentence has an unnecessary comma?",
       ['Aiden grabbed his helmet, and raced out the door.', 'Aiden grabbed his helmet, and he raced outside.',
        'Aiden grabbed his helmet and raced out the door.', 'Grabbing his helmet, Aiden raced out the door.'], 0,
       'Is there a new subject after “and”?',
       ['A comma before “and” is needed only if a full sentence follows.',
        'In the first version, “raced out the door” has no subject of its own.',
        'Aiden is doing both actions: one subject, two verbs.',
        'So that comma is unnecessary.'],
       '**Aiden grabbed his helmet, and raced out the door.** One subject with two verbs takes no comma before “and.”',
       'Add “he” and the comma becomes correct.')
    qq(Q, 2, "Which sentence punctuates its introductory adverb clause correctly?",
       ['When the whistle blew, the swimmers dove in.', 'When the whistle blew the swimmers, dove in.',
        'When, the whistle blew the swimmers dove in.', 'When the whistle, blew the swimmers dove in.'], 0,
       'Where does the “when” clause end?',
       ['The introductory clause is “When the whistle blew.”',
        'A comma goes at the end of an introductory adverb clause.',
        'Then comes the main clause, “the swimmers dove in.”',
        'So the first version is correct.'],
       '**When the whistle blew, the swimmers dove in.** The comma separates the introductory clause from the main clause.',
       'Without it, a reader might hear “the whistle blew the swimmers.”')

    ship(C, Q, 'unit-eng-gram-commas', 'Grammar Test · 3 Commas',
         'content/eng-grammar-commas.json',
         'The comma rules the grammar test practice deck asks you to apply when you add commas to a quotation: '
         'series, coordinate adjectives, a comma before a coordinating conjunction joining two sentences, direct '
         'address, interjections and repeated words, introductory elements, and extra information.',
         'The deck’s add-the-commas items each hide several different rules in one passage. Naming the rule for '
         'each comma is how you put every one in the right place and none in the wrong one.',
         [('Add commas to a passage and name the rule behind each one', 'source'),
          ('Tell coordinate adjectives from cumulative ones', 'source'),
          ('Use a comma before a coordinating conjunction only between two complete sentences', 'source'),
          ('Set off direct address, interjections and appositives', 'source')],
         'Built from the class’s grammar test practice deck (answers in its speaker notes); the rule cards are '
         'ours. The deck’s two add-the-commas passages (one used twice) were checked and their answers are right. '
         'One fine point is on a card only: the old-fashioned “O” used when calling out takes no comma, '
         'while “Oh” does, which is why the deck writes “O look, look!”' + NOTE_TAIL,
         ('Say the rule out loud for every comma, then a round of 10.', 15))


# ─────────────────────────────────────────── 4 · Agreement and sentence errors
def agreement():
    C, Q = [], []
    card(C, 'Sentence fragment',
         "**A group of words punctuated as a sentence that is missing a subject, a main verb, or a complete thought.**"
         "\n• A dependent clause alone is a fragment: “Because the bus was late.”",
         hint='Who did what? If one is missing, it is a fragment.', frm='added')
    card(C, 'Fixing a missing subject',
         "**Add a subject that does the action.**"
         "\n• Deck example: “Runs from the park northward to the bench and then south.”"
         "\n• Fixed: “The path runs from the park northward to the bench and then south.”",
         hint='Who or what runs?')
    card(C, 'Fixing a missing main verb',
         "**A long subject with clauses attached still needs a main verb.**"
         "\n• Deck example: “Scout, who is often stopped by the expectation that something will be in the tree …”"
         "\n• Fixed by adding “… is the main character of the story.”",
         hint='Scout … what? Give her a verb.')
    card(C, 'Parallel structure',
         "**Items in a list or pair use the same grammatical form.**"
         "\n• Deck example: “Mary likes hiking, swimming, and to ride a bicycle” → “hiking, swimming, and riding a bike.”"
         "\n• All -ing, or all “to” verbs, or all adjectives: never a mix.",
         hint='Match the first item.')
    card(C, 'Subject–verb agreement',
         "**A singular subject takes a singular verb; a plural subject takes a plural verb.**"
         "\n• Singular present verbs usually end in -s: the dog runs, the dogs run."
         "\n• Ignore prepositional phrases between them: “The box of photos sits.”",
         hint='Cross out “of …” phrases first.', frm='added')
    card(C, 'Always-singular pronouns',
         "**Each, either, neither, one, and every -one, -body and -thing word are singular.**"
         "\n• Deck example: “Each of the tigers looks at ease in its cage.”"
         "\n• “of the tigers” does not change it: each is still one.",
         hint='Each = each one.')
    card(C, 'Some, any, none, all, most',
         "**These can be singular or plural: look at the noun after “of.”**"
         "\n• Deck example: “Some of the cereal always falls” — cereal is one mass, so singular."
         "\n• “Some of the cookies fall” — cookies are many, so plural.",
         hint='SANAM: check the noun after “of.”')
    table(C, {'title': 'Indefinite pronouns', 'head': ['Always singular', 'Always plural', 'Depends on the noun after “of”'],
              'rows': [['each, either, neither, one', 'both, few', 'some'],
                       ['everyone, everybody, everything', 'many, several', 'any, none'],
                       ['someone, anybody, nobody', 'others', 'all, most']],
              'note': 'Cross out any phrase between the subject and the verb before choosing.'})
    card(C, '“There is” and “there are”',
         "**After “there,” the subject comes AFTER the verb, so find it first.**"
         "\n• Deck example: “there is always my pet raccoon waiting” — one raccoon, so is."
         "\n• “There are two raccoons” — plural.",
         hint='There is one, there are many.')
    card(C, 'Pronoun–antecedent agreement',
         "**A pronoun must match the noun it stands for in number.**"
         "\n• Singular antecedent → its, his, her: “Each of the tigers looks at ease in its cage.”"
         "\n• Plural antecedent → they, their.",
         hint='Find the antecedent, then match it.')
    card(C, 'Unclear pronoun reference',
         "**If a pronoun could point to two different nouns, rewrite so only one meaning is possible.**"
         "\n• Deck example: “After the planes unloaded the passengers, they left the terminal.” Who left?"
         "\n• Fixed: “After they were unloaded from the plane, the passengers left the terminal.”",
         hint='Two possible antecedents = rewrite.')
    card(C, 'A pronoun with two possible people',
         "**Replace the pronoun with the person's name, or reorder the sentence.**"
         "\n• Deck example: Washington and Adams had a difficult relationship, “which he wrote about.” Which he?"
         "\n• Fixed by naming Adams as the writer.",
         hint='Name the person.')
    card(C, '“It” for a situation',
         "**“It” can stand for a whole situation, not a person.**"
         "\n• “Any of the players will compete if it means they can win” — it = competing; they = the players."
         "\n• So it takes means, and they matches the plural players.",
         hint='It means what? The situation.')

    qq(Q, 1, "Which of these is a sentence fragment?",
       ['Sprinted across the field and over the fence.', 'The fox sprinted across the field.',
        'Sprint across the field!', 'The fox sprinted, and the hound followed it.'], 0,
       'Who sprinted?',
       ['Check each for a subject and a verb.',
        '“Sprint across the field!” is a command; the subject “you” is understood.',
        '“Sprinted across the field and over the fence” never says who sprinted.',
        'So it is the fragment.'],
       '**Sprinted across the field and over the fence.** It has a verb but no subject, and it is not a command.',
       'Commands are complete: the subject is an understood “you.”')
    qq(Q, 2, "“The scientist, who had studied volcanoes for thirty years and written two books about them.” What is the best fix?",
       ['Give “scientist” a main verb, like “led the trip”', 'Delete the comma that follows the word “scientist”',
        'Change “who” to “which” to fix the clause', 'Put a period after “thirty years” and stop there'], 0,
       'The scientist … did what?',
       ['The subject is “The scientist.”',
        'Everything after it belongs to the “who” clause.',
        'The scientist never gets a main verb of her own.',
        'Adding one, like “led the trip,” makes it a sentence.'],
       '**Give “scientist” a main verb, like “led the trip.”** A long clause after the subject does not count as the main verb.',
       'Same problem as a subject followed by only a clause: finish the thought.')
    qq(Q, 2, "Why is “Because the bus broke down on the highway.” a fragment?",
       ['It is a dependent clause standing alone', 'It has no subject, so nobody does anything',
        'It has no verb, so nothing happens in it', 'It is too short to be a sentence'], 0,
       'What does “Because” do to the clause?',
       ['The words have a subject (bus) and a verb (broke down).',
        'But “Because” makes the clause depend on another one.',
        'A dependent clause cannot stand alone.',
        'So it is a fragment; it needs a main clause.'],
       '**It is a dependent clause standing alone.** “Because” leaves the reader waiting for what happened as a result.',
       'Length has nothing to do with it: “Birds sing.” is a sentence.')
    qq(Q, 2, "Which sentence has parallel structure?",
       ['Our coach told us to stretch, to hydrate, and to rest.', 'Our coach told us to stretch, hydrating, and to rest.',
        'Our coach told us stretching, to hydrate, and rest.', 'Our coach told us to stretch, hydrate, and resting.'], 0,
       'Every item in the list should match.',
       ['Look at the three items in each list.',
        'Only the first uses the same form every time: to stretch, to hydrate, to rest.',
        'The others mix infinitives with -ing words.',
        'So the first sentence is parallel.'],
       '**Our coach told us to stretch, to hydrate, and to rest.** All three items are infinitives.',
       'Same job, same form.')
    qq(Q, 3, "“The new library is quiet, spacious, and has comfortable chairs.” Which revision is parallel?",
       ['The new library is quiet, spacious, and comfortable.', 'The new library is quiet, has space, and comfortable.',
        'The new library is quiet, spacious, and it has chairs.', 'The new library is quieting, spacious, and comfy.'], 0,
       'The first two items are adjectives.',
       ['“quiet” and “spacious” are adjectives.',
        '“has comfortable chairs” is a verb phrase, so the list is not parallel.',
        'Turn the third item into an adjective too: comfortable.',
        'So “quiet, spacious, and comfortable” is parallel.'],
       '**The new library is quiet, spacious, and comfortable.** All three items are now adjectives.',
       'Match the form of the items that are already there.')
    qq(Q, 1, "Which verb is correct? “Each of the puppies ___ a blue collar.”",
       ['wears', 'wear', 'are wearing', 'have worn'], 0,
       'Cross out “of the puppies.”',
       ['Cross out the phrase “of the puppies.”',
        'The subject is “Each.”',
        '“Each” is always singular.',
        'So the singular verb “wears” is correct.'],
       '**wears.** The subject is “Each,” which is singular; “puppies” is inside a prepositional phrase.',
       'The noun nearest the verb is not always the subject.')
    qq(Q, 2, "Which verb is correct? “Some of the milk ___ spilled on the floor.”",
       ['has', 'have', 'were', 'are'], 0,
       'Is milk one mass or many things?',
       ['“Some” can be singular or plural.',
        'Look at the noun after “of”: milk.',
        'Milk cannot be counted one by one, so it is singular.',
        'So the singular verb “has” is correct.'],
       '**has.** With some, any, none, all and most, the noun after “of” decides, and milk is singular.',
       'Like the deck’s “Some of the cereal always falls.”')
    qq(Q, 2, "Which verb is correct? “Most of the marbles ___ under the couch whenever the floor tilts.”",
       ['roll', 'rolls', 'is rolling', 'has rolled'], 0,
       'Marbles: one or many?',
       ['“Most” can be singular or plural.',
        'Look at the noun after “of”: marbles.',
        'Marbles are many separate things, so it is plural.',
        'So the plural verb “roll” is correct.'],
       '**roll.** “Most of the marbles” is plural because marbles is plural, and a plural subject takes the verb without -s.',
       'Change “marbles” to “sand” and it would become “rolls.”')
    qq(Q, 2, "Which verb is correct? “There ___ two squirrels in the bird feeder again.”",
       ['are', 'is', 'was', 'has been'], 0,
       'Find the subject after the verb.',
       ['“There” is never the subject.',
        'The subject comes after the verb: two squirrels.',
        'Two squirrels is plural.',
        'So the plural verb “are” is correct.'],
       '**are.** The real subject, “two squirrels,” follows the verb and is plural.',
       'There is one, there are many.')
    qq(Q, 2, "Which verb is correct? “The box of old photographs ___ in the attic.”",
       ['sits', 'sit', 'are sitting', 'have sat'], 0,
       'What is in the attic?',
       ['Cross out the phrase “of old photographs.”',
        'The subject is “The box.”',
        'One box is singular.',
        'So the singular verb “sits” is correct.'],
       '**sits.** The subject is “box,” not “photographs,” which sits inside a prepositional phrase.',
       'Cross out “of …” before you choose a verb.')
    qq(Q, 2, "Which pronoun is correct? “Neither of the girls remembered ___ umbrella.”",
       ['her', 'their', 'its', 'them'], 0,
       'Neither = not either one.',
       ['The antecedent is “Neither,” not “girls.”',
        '“Neither” is always singular.',
        'It refers to one girl at a time.',
        'So the singular pronoun “her” matches.'],
       '**her.** “Neither” is singular, and it refers to a girl, so the pronoun is “her.”',
       '“Their” would match “girls,” but girls is not the antecedent.')
    qq(Q, 2, "Which pronoun is correct? “Every one of the bicycles had a bell on ___ handlebars.”",
       ['its', 'their', 'it’s', 'his'], 0,
       '“Every one” is one bicycle at a time.',
       ['The antecedent is “Every one,” which is singular.',
        'It refers to a bicycle, a thing.',
        'The singular possessive for a thing is “its.”',
        '“It’s” means “it is,” so it cannot show ownership.'],
       '**its.** “Every one” is singular and refers to a thing, so the possessive is “its,” with no apostrophe.',
       'It’s = it is. Its = belonging to it.')
    qq(Q, 2, "Which pronoun is correct? “Any of the runners can enter if ___ register by Friday.”",
       ['they', 'it', 'he or she', 'each'], 0,
       'Any of the runners: one or many?',
       ['“Any” can be singular or plural.',
        'Look at the noun after “of”: runners, which is plural.',
        'The verb “register” is plural too.',
        'So the plural pronoun “they” matches.'],
       '**they.** “Any of the runners” is plural, and the plural verb “register” needs a plural subject.',
       '“He or she” would need “registers.”')
    qq(Q, 3, "Which choices are correct? “Any of the campers can join the hike if (it/they) (means/mean) (it/they) can get back before dark.”",
       ['it, means, they', 'they, mean, they', 'it, means, it', 'they, means, it'], 0,
       'What does the first pronoun stand for?',
       ['The first pronoun stands for the situation: joining the hike.',
        'A situation is singular: “it means.”',
        'The second pronoun stands for the campers, which is plural.',
        'So the answer is it, means, they.'],
       '**it, means, they.** “It” is the situation and takes “means”; “they” is the campers.',
       'Two pronouns, two different antecedents.')
    qq(Q, 3, "Which choices are correct? “Each of the backpacks (has/have) a pocket on (its/their) side, and there (is/are) a water bottle in every pocket.”",
       ['has, its, is', 'have, their, are', 'has, their, is', 'have, its, are'], 0,
       'Each is singular, and so is one water bottle.',
       ['“Each” is singular, so the verb is “has.”',
        'The pronoun for each backpack is the singular “its.”',
        'After “there,” the subject is “a water bottle,” singular.',
        'So the answer is has, its, is.'],
       '**has, its, is.** Each is singular, so verb and pronoun are singular; “a water bottle” takes “is.”',
       'Find the true subject for every blank separately.')
    qq(Q, 3, "“When Rosa called Mia, she was upset.” Which revision makes the pronoun reference clear?",
       ['Rosa was upset when she called Mia.', 'When Rosa called Mia, she was very upset.',
        'When she called Mia, Rosa’s friend cried.', 'Mia and Rosa talked, and she was upset.'], 0,
       'Who was upset?',
       ['In the original, “she” could be Rosa or Mia.',
        'A clear revision leaves only one possible meaning.',
        '“Rosa was upset when she called Mia” names who was upset first.',
        'The other versions still leave “she” unclear.'],
       '**Rosa was upset when she called Mia.** Naming Rosa as the one who was upset removes the doubt.',
       'When a pronoun could mean two people, name one of them.')
    qq(Q, 3, "“After the trucks delivered the boxes, they were stacked in the hallway.” Which revision is clearest?",
       ['The boxes were stacked in the hallway after the trucks delivered them.',
        'After the trucks delivered the boxes, they were all stacked up.',
        'After they delivered the boxes, they were stacked in the hallway.',
        'The trucks delivered the boxes, and they were stacked in the hall.'], 0,
       'What was stacked: trucks or boxes?',
       ['In the original, “they” could mean the trucks or the boxes.',
        'The clear version names the boxes as the thing stacked.',
        'Then “them” can only mean the boxes, since trucks cannot deliver themselves.',
        'So the first revision is clearest.'],
       '**The boxes were stacked in the hallway after the trucks delivered them.** It names what was stacked, so the pronoun has one possible antecedent.',
       'Like the deck’s planes and passengers.')

    ship(C, Q, 'unit-eng-gram-agree', 'Grammar Test · 4 Agreement and Sentence Errors',
         'content/eng-grammar-agreement.json',
         'The sentence repairs the grammar test practice deck asks for: fixing fragments, rewriting for parallel '
         'structure, choosing verbs and pronouns that agree with their subjects and antecedents (including '
         'each, some and “there is”), and fixing unclear pronoun reference.',
         'These are the “select the correct form” and “fix the sentence” items on the deck. Each one comes down '
         'to finding the real subject or the real antecedent first.',
         [('Fix a fragment that is missing a subject or a main verb', 'source'),
          ('Rewrite a list with parallel structure', 'source'),
          ('Choose the verb and pronoun that agree with indefinite pronouns, “some of” and “there is”', 'source'),
          ('Fix unclear pronoun reference', 'source')],
         'Built from the class’s grammar test practice deck (answers in its speaker notes); the rule cards are '
         'ours. Every answer in this part of the deck checks out. One deck sentence reads “Any of persons will '
         'compete…”, probably missing “the”; its answer (it, means, they) is right either way, and the same '
         'shape is practiced here with a fresh sentence.' + NOTE_TAIL,
         ('For every blank, find the real subject first. Then a round of 10.', 15))


if __name__ == '__main__':
    verbals(); clauses(); commas(); agreement()
