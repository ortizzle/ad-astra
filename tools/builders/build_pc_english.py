# Sedona's English 8 Pre-Comp review (Tue 12/15): three fresh practice tests
# on a "Pre-Comp Review" shelf, calibrated to the class's own study guide.
#
# Source: "Pre comps review 2026" and its answer key (Drive, English 8 Pre
# Comp Review folder). Nine pages. Pages 1-3 and 8-9 have a text layer; pages
# 4-7 (reading comprehension, writing tools, subject-verb agreement, verbals)
# are images with the key's answers boxed in red, so they were rendered with
# pypdfium2 and read as pictures. The guide is a mix of matching, true/false,
# multiple choice and rewrite-the-sentence items, so it is NOT built as a
# paper-entry guide: the key's answers become recap cards (from:'source'), and
# every graded question is a fresh scenario written here (from:'added').
#
# What the guide covers, which sets the three tests:
#   Literary elements and devices: character types, point of view, direct and
#     indirect characterization, character dynamics, author vs narrator,
#     theme/tone/mood/diction/imagery/motif, irony (four kinds plus sarcasm),
#     foreshadowing vs prediction.                         -> Practice Test 1
#   Grammar: collective-noun agreement, subjective/objective pronouns,
#     gerunds/participles/infinitives, nine comma rules, misplaced and
#     dangling modifiers, verb tense consistency.          -> Practice Test 2
#   Reading and writing: inference, annotation, expository vs persuasive, the
#     five writing steps, the six traits, reliable sources, body-paragraph
#     parts, literary analysis, and the figurative-language list.
#                                                          -> Practice Test 3
# There is no vocabulary section, so Wordly Wise is not on this review.
#
# Where the key reads wrong or disagrees with the guide's own side notes, the
# point is taught on a card and graded NOWHERE (the v141 / v203 rule: a
# question that drills her against the answer key is worse than none):
#   * Characterization T/F #2 is keyed FALSE; the guide's own definition of
#     indirect characterization makes the statement TRUE.
#   * "It was a dark, stormy night": the writer's device is keyed Suspense and
#     the reader's strategy Foreshadowing; the guide's side note says the
#     writer foreshadows and the reader predicts. Only an unambiguous
#     writer-foreshadows item is graded, with Suspense not offered.
#   * "The teachers (has / have)" is keyed "has"; teachers is a plain plural.
#   * Misplaced modifier #1 ("honey bees, who moved") and #4 ("A pillow fell
#     ... while driving", still dangling) model answers.
#   * Comma #1 misses the commas between "huge, colorful, and ugly"; comma #4
#     misses the one before the appositive "Charm, another fashion journal".
#   * The writing-process order is left blank on the key; the order taught is
#     ours, from the five step descriptions.
#   * The irony definitions are numbered 1, 2, 2, 3, so the key's "3" and "4"
#     mean the third and fourth definitions.
# Run: python3 tools/builders/build_pc_english.py
import sys, os, json, io, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from unit_common import card, q, build, REPO

SRC = 'Pre comps review 2026 study guide and answer key (Drive, English 8 Pre Comp Review folder)'
LATE_TKAM = ['trial', 'verdict', 'guilty', 'lynch', 'the mob', 'jailhouse', 'mayella',
             'missionary', 'dill runs away', 'under the bed', 'under her bed', 'testif',
             'bob ewell', 'courtroom', 'jury', 'tom robinson']


def qq(Q, lv, text, opts, ans, hint, steps, main, tip, passage=None, kind='mc'):
    q(Q, lv, text, opts, ans, hint, steps, main, tip, frm='added', kind=kind)
    if passage:
        assert len(passage.split()) <= 45, (text, len(passage.split()))
        Q[-1]['passage'] = passage


def table(C, t):
    C[-1]['graph'] = {'table': t}


def finish(path, uid, n, tkam_safe):
    """build() writes the house defaults (draft, quarter 1). Pre-Comp study
    sets ship LIVE (no `status`), as second-quarter material, one sitting."""
    fp = os.path.join(REPO, path)
    d = json.load(io.open(fp, encoding='utf-8'))
    u = d['records'][uid]
    u.pop('status', None)
    u['quarter'] = 2
    u['precomp'] = True
    u['round'] = n
    blob = json.dumps(u, ensure_ascii=False)
    low = blob.lower()
    assert not re.search(r'n[i1]gg', low), 'slur'
    assert '!' not in ''.join([x['q'] + x['ex']['main'] + x['ex']['tip'] + ''.join(x['opts'])
                               for x in u['questions']] + [c['def'] for c in u['cards']]), 'exclamation'
    for bad in ('colour', 'favour', 'organise', 'practise', 'behaviour', 'neighbour'):
        assert bad not in low, ('British spelling', bad)
    if tkam_safe:
        hits = [t for t in LATE_TKAM if t in low]
        assert not hits, ('TKAM tell past chapter 13', hits)
    for x in u['questions']:
        assert not re.match(r'^(the same|that same|this same|in the same|using the same)\b', x['q'], re.I), x['id']
        a = x['opts'][x['ans']]
        assert len(a) < 8 or a.lower() not in x['q'].lower(), ('stem holds its own answer', x['id'])
    io.open(fp, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1))


def ship(C, Q, uid, title, path, summary, why, objectives, note, nxt, tkam_safe=True):
    build('ad-astra', C, Q, uid, title, 'english', summary, why, objectives, note, nxt,
          path, SRC, SRC, offset_hours=3, round_=len(Q), prep_=True, libv_=1)
    finish(path, uid, len(Q), tkam_safe)


NOTE_HEAD = ('Built from the class study guide "Pre comps review 2026" and its answer key '
             '(Drive, English 8 Pre Comp Review folder). Pages 4-7 are images and were read '
             'as rendered pages. The key’s answers are on the cards as class material; '
             'every graded question is a fresh scenario written for this app, not a copy '
             'of the guide. The guide has no vocabulary section, so Wordly Wise is not part '
             'of this review. ')


# ─────────────────────────────── 1 · Literary elements and devices
def test1():
    C, Q = [], []
    card(C, 'Character types',
         "**Protagonist leads, antagonist opposes, and a foil sharpens another character by contrast.**"
         "\n• Round = depth; flat = little depth."
         "\n• Dynamic = changes; static = stays the same.",
         hint='Two separate questions: how deep, and does it change.')
    table(C, {'title': 'Seven character types (class key)', 'head': ['Type', 'What it means'],
              'rows': [['Protagonist', 'the leading or a major character'],
                       ['Antagonist', 'the character or force that opposes the protagonist'],
                       ['Foil', 'enhances another character through contrast'],
                       ['Round', 'depth, a complex personality'],
                       ['Flat', 'little complex emotion, goals or personality'],
                       ['Dynamic', 'changes and evolves through the story'],
                       ['Static', 'does not change from start to end']],
              'rowHead': True})
    card(C, 'Round vs. dynamic',
         "**Round is about depth; dynamic is about change.**"
         "\n• A character can be round and static, or flat and dynamic."
         "\n• Ask the two questions separately.",
         hint='Depth is a measurement; change is a journey.', frm='added')
    card(C, 'Point of view',
         "**Who tells the story, and how much of the characters’ minds the teller can see.**"
         "\n• Narrative voice is different: the style and tone of the telling."
         "\n• Related, but not the same thing.",
         hint='Look for the pronouns, then for whose thoughts you get.')
    table(C, {'title': 'Five points of view (class key)', 'head': ['Point of view', 'Clue'],
              'rows': [['First person', 'a character tells it with "I" and "we"'],
                       ['Second person', 'the reader is addressed as "you"'],
                       ['Third person omniscient', 'all-knowing: every character’s thoughts'],
                       ['Third person limited', 'outside narrator, ONE character’s thoughts'],
                       ['Third person objective', 'a spectator: actions only, no thoughts']],
              'rowHead': True})
    card(C, 'Direct characterization',
         "**The narrator tells you outright what a character is like.**"
         "\n• “She was the bravest girl in the class.”")
    card(C, 'Indirect characterization',
         "**You work out what a character is like from the character’s own speech, actions and appearance.**"
         "\n• Show, don’t tell."
         "\n• By the guide’s own definition, the statement on the key’s second true/false item is TRUE.",
         hint='Indirect = you do the detective work.')
    card(C, 'Character dynamics',
         "**The interactions between characters that create tension and move the plot forward.**"
         "\n• Characterization builds ONE character."
         "\n• Dynamics is what happens BETWEEN them.",
         hint='Dynamics needs at least two people in the room.')
    card(C, 'Author and narrator',
         "**The author writes the story; the narrator tells it from inside.**"
         "\n• To Kill a Mockingbird: Harper Lee is the author, Scout Finch the narrator."
         "\n• A narrator can be reliable or unreliable.")
    card(C, 'Six literary devices',
         "**Theme, tone, mood, diction, motif and imagery each answer a different question.**",
         hint='Tone is the writer’s attitude; mood is the reader’s feeling.')
    table(C, {'title': 'Match the device (class key)', 'head': ['Device', 'What it is'],
              'rows': [['Theme', 'the overall message about life or human nature'],
                       ['Tone', 'the writer’s attitude toward the story'],
                       ['Mood', 'the feeling the writer evokes in the reader'],
                       ['Diction', 'the author’s word choice'],
                       ['Motif', 'a feature or idea that recurs across a story'],
                       ['Imagery', 'words that appeal to the five senses']],
              'rowHead': True})
    card(C, 'Dialogue, tone and mood',
         "**True: a character’s dialogue can set the tone of a scene, and tone shapes the mood.**"
         "\n• Tone is created through word choice, dialogue included.")
    card(C, 'Four kinds of irony',
         "**Irony is a gap between what is said, expected or known and what is real.**"
         "\n• Sarcasm is a mocking kind of verbal irony."
         "\n• Cosmic irony is a kind of situational irony.")
    table(C, {'title': 'Four kinds of irony (class key)', 'head': ['Irony', 'What happens'],
              'rows': [['Dramatic', 'the audience knows something the characters do not'],
                       ['Verbal', 'a character says the opposite of what they mean'],
                       ['Situational', 'the opposite of what you expect happens'],
                       ['Cosmic', 'fate or the universe seems to play a cruel joke']],
              'rowHead': True,
              'note': 'The guide numbers its definitions 1, 2, 2, 3; the key’s 3 and 4 mean the third and fourth.'})
    card(C, 'Sarcasm and cosmic irony',
         "**Sarcasm is mocking verbal irony; cosmic irony is fate playing a cruel joke.**"
         "\n• Both are sub-types the guide says some now treat as their own kinds."
         "\n• Sarcasm needs a mocking tone; cosmic irony needs no speaker at all.")
    card(C, 'Foreshadowing and prediction',
         "**The writer foreshadows; the reader predicts.**"
         "\n• A hint planted by the writer is foreshadowing."
         "\n• A reader’s guess about what comes next is a prediction."
         "\n• The guide’s side note says this; the key’s two storm answers do not match it.",
         hint='Writer plants, reader guesses.')

    # Character types
    qq(Q, 1, 'Which character type exists mainly to make another character stand out by contrast?',
       ['Foil', 'Antagonist', 'Static character', 'Flat character'], 0,
       'Think about what the character is FOR, not what it does in the plot.',
       ['An antagonist opposes the protagonist.', 'A static character simply does not change.',
        'A flat character has little depth.', 'A character built to contrast with another is a foil.'],
       '**Foil.** A foil sharpens another character by contrast, the way a plain frame makes a painting pop.',
       'A foil does not have to be an enemy; best friends are often foils.')
    qq(Q, 2, 'Lena is the main character of this story. What role does Marcus play?',
       ['Antagonist', 'Foil', 'Protagonist', 'Narrator'], 0,
       'Who is working against whom?',
       ['Lena is the protagonist.', 'Marcus works against her goal, day after day.',
        'Nothing says he is there to contrast with her.', 'The one who opposes the protagonist is the antagonist.'],
       '**Antagonist.** Marcus opposes Lena’s goal, which is the antagonist’s job.',
       'A foil contrasts; an antagonist blocks.',
       passage='Every afternoon Marcus tore down the posters Lena hung for the science club, and every '
               'morning she hung new ones. By Friday he had started hiding her tape.')
    qq(Q, 2, 'Which term fits Tessa?',
       ['Dynamic character', 'Static character', 'Flat character', 'Foil'], 0,
       'Compare Tessa in chapter one with Tessa at the end.',
       ['In chapter one she shuts the new girl out.', 'By the end she saves her a seat and defends her.',
        'She has changed.', 'A character who changes is dynamic.'],
       '**Dynamic character.** Tessa changes from cold to loyal across the story.',
       'Change = dynamic. No change = static.',
       passage='In chapter one, Tessa refuses to speak to the new girl. By the last chapter she is the one '
               'saving her a seat and defending her to the whole lunch table.')
    qq(Q, 3, 'A grumpy shopkeeper appears in three scenes, says the same two lines each time, and never '
             'reveals a thought or a goal. Which pair of labels fits him best?',
       ['Flat and static', 'Round and dynamic', 'Flat and dynamic', 'Round and static'], 0,
       'Answer two questions: how deep is he, and does he change?',
       ['No thoughts or goals means little depth: flat.', 'The same two lines every time means no change: static.',
        'Put the two answers together.'],
       '**Flat and static.** He has no depth (flat) and never changes (static).',
       'Depth and change are separate scales; check both.')
    qq(Q, 3, 'A heroine starts out cruel and ends kind, but readers learn almost nothing about her thoughts '
             'or past. A classmate calls her round because she changes. What has the classmate mixed up?',
       ['Changing makes her dynamic; round is about depth', 'Changing makes her round; dynamic is about depth',
        'Changing makes her a foil to everyone around her', 'Changing makes her the antagonist of the story'], 0,
       'Which label is about change, and which is about depth?',
       ['She changes, so she is dynamic.', 'We learn almost nothing about her, so she is not deep: flat.',
        'The classmate used the depth word for change.'],
       '**Changing makes her dynamic; round is about depth.** She is flat and dynamic.',
       'A character can change a lot and still be thin on the page.')

    # Point of view
    POV = ['First person', 'Second person', 'Third person limited', 'Third person objective',
           'Third person omniscient']
    def pov(lv, passage, right, others, steps, main, tip):
        opts = [right] + others
        qq(Q, lv, 'Which point of view is this passage told from?', opts, 0,
           'Find the pronouns, then ask whose thoughts you can see.', steps, main, tip, passage=passage)
    pov(1, 'I pressed my ear to the door. Whatever my brothers were planning, they were whispering, and I '
           'was sure it involved my bike.',
        'First person', ['Second person', 'Third person limited', 'Third person objective'],
        ['The narrator says "I" and "my".', 'The narrator is a character inside the story.',
         'A character telling the story with "I" is first person.'],
        '**First person.** A character inside the story tells it with "I".',
        'Watch for "I" outside of quotation marks.')
    pov(1, 'You step off the bus into the cold. You count the windows of the school and wonder which one '
           'will be yours.',
        'Second person', ['First person', 'Third person limited', 'Third person omniscient'],
        ['The passage talks to "you".', 'The reader is put into the scene.',
         'Addressing the reader as "you" is second person.'],
        '**Second person.** The narration addresses the reader as "you".',
        'Second person is rare in novels and common in instructions.')
    pov(2, 'Ravi hoped no one noticed his shaking hands. Across the room, his sister was already plotting '
           'her escape, and the coach was silently counting the minutes until lunch.',
        'Third person omniscient', ['Third person limited', 'Third person objective', 'First person'],
        ['The narrator uses "he", "his" and "her": outside the story.',
         'We get Ravi’s hope, his sister’s plotting AND the coach’s silent counting.',
         'Three minds at once means the narrator knows everything.'],
        '**Third person omniscient.** An outside narrator reads several characters’ thoughts.',
        'One mind = limited. Many minds = omniscient. No minds = objective.')
    pov(2, 'Nora set the envelope on the table. Her father picked it up, turned it over twice, and put it '
           'down without a word. The clock ticked.',
        'Third person objective', ['Third person omniscient', 'Third person limited', 'Second person'],
        ['An outside narrator uses "her" and "it".', 'We see actions only: setting, turning, putting down.',
         'Nobody’s thoughts are given.', 'Actions with no thoughts is objective.'],
        '**Third person objective.** The narrator is a spectator who reports actions and no thoughts.',
        'Objective narration works like a camera.')
    pov(3, 'Dev wondered whether the dog would ever trust him. The dog only stared, its ears flat, and Dev '
           'could not tell what it wanted.',
        'Third person limited', ['Third person omniscient', 'Third person objective', 'First person'],
        ['The narrator is outside the story: "Dev", "him".', 'We get Dev’s thoughts: he wondered.',
         'We do NOT get the dog’s; Dev cannot tell what it wants.', 'One character’s mind is limited.'],
        '**Third person limited.** An outside narrator shows only Dev’s thoughts.',
        'If the narrator could see the dog’s mind too, it would be omniscient.')

    # Characterization and dynamics
    qq(Q, 1, 'How is this writer building the character?',
       ['Direct characterization', 'Indirect characterization', 'Character dynamics', 'Foreshadowing'], 0,
       'Does the narrator tell you, or make you work it out?',
       ['The narrator states the trait: "the most generous man".', 'You are told, not shown.',
        'Telling outright is direct characterization.'],
       '**Direct characterization.** The narrator says outright that he is generous.',
       'A trait word in the narrator’s voice is the sign of direct characterization.',
       passage='Grandpa Leo was the most generous man on Elm Street, and everyone knew it.')
    qq(Q, 2, 'How is this writer building the character?',
       ['Indirect characterization', 'Direct characterization', 'Character dynamics', 'Point of view'], 0,
       'Is any trait named, or only actions?',
       ['No trait word appears.', 'Jada counts her coins, gives them away, and walks home in the rain.',
        'You work out that she is generous from what she does.', 'That is indirect characterization.'],
       '**Indirect characterization.** Her actions show her generosity without naming it.',
       'Indirect = shown through speech, actions and appearance.',
       passage='Jada counted her coins twice, then slid the whole pile across the counter for the '
               'stranger’s bus fare and walked home in the rain.')
    qq(Q, 2, 'Two rivals are forced to share a lab table, and every scene between them crackles with tension '
             'that pushes the story toward a showdown. Which term names what the writer is using?',
       ['Character dynamics', 'Direct characterization', 'Indirect characterization', 'Point of view'], 0,
       'Is this about one character, or about what happens between two?',
       ['The tension lives between the two rivals.', 'It drives the plot toward a showdown.',
        'Interactions that create tension and move the plot are character dynamics.'],
       '**Character dynamics.** The rivals’ interactions create tension and push the plot forward.',
       'Characterization builds a person; dynamics is the spark between people.')

    # Devices
    qq(Q, 1, 'Which device is the writer’s attitude toward the subject?',
       ['Tone', 'Mood', 'Theme', 'Diction'], 0,
       'Whose attitude: the writer’s or the reader’s?',
       ['Mood is the reader’s feeling.', 'Theme is the message.', 'Diction is word choice.',
        'The writer’s attitude is tone.'],
       '**Tone.** Tone is the writer’s attitude; mood is what the reader feels.',
       'Tone = the writer. Mood = the reader.')
    qq(Q, 2, 'Which device does this passage lean on most?',
       ['Imagery', 'Theme', 'Motif', 'Dramatic irony'], 0,
       'Which senses does it reach?',
       ['Fog swallowing the pier: sight.', 'Water slapping, a lamp buzzing: sound.',
        'Words that appeal to the senses are imagery.'],
       '**Imagery.** Sight and sound details put you on the pier.',
       'Name the senses a passage reaches and you have found its imagery.',
       passage='Fog swallowed the pier. Somewhere below, water slapped the pilings, and the one working '
               'lamp buzzed and flickered.')
    qq(Q, 2, 'A story’s ending leaves readers with the idea that people are worth more than their worst '
             'mistakes. Which device is that idea?',
       ['Theme', 'Motif', 'Mood', 'Imagery'], 0,
       'Is it a recurring object, a feeling, or a message about life?',
       ['It is a lesson about human nature.', 'It is not an object that recurs (motif).',
        'It is not a feeling (mood) or a sense detail (imagery).', 'A message about life is a theme.'],
       '**Theme.** The overall message about life or human nature is the theme.',
       'State a theme as a full sentence about life, not one word.')
    qq(Q, 3, 'A writer calls the same old car a "rattletrap" in one draft and a "classic" in another. '
             'Which device changed, and what changed along with it?',
       ['Diction, and with it the tone', 'Imagery, and with it the theme', 'Motif, and with it the mood',
        'Theme, and with it the plot'], 0,
       'What exactly did the writer swap out?',
       ['Only one word changed: word choice is diction.', '"Rattletrap" sounds mocking; "classic" sounds admiring.',
        'The writer’s attitude, the tone, changed with the word.'],
       '**Diction, and with it the tone.** Word choice carries the writer’s attitude.',
       'Tone is created through the author’s word choice.')

    # Irony
    qq(Q, 2, 'What kind of irony is this?',
       ['Dramatic irony', 'Verbal irony', 'Situational irony', 'Cosmic irony'], 0,
       'Who knows what?',
       ['The audience can see the burglar.', 'The homeowner cannot.',
        'The audience knowing what a character does not is dramatic irony.'],
       '**Dramatic irony.** You know about the burglar; the homeowner does not.',
       'Dramatic irony lives in the gap between audience and character.',
       passage='In a movie, the audience watches a burglar slip into the hall closet while the homeowner '
               'tells a friend on the phone how safe the neighborhood is.')
    qq(Q, 1, 'What kind of irony is this?',
       ['Verbal irony', 'Dramatic irony', 'Situational irony', 'Cosmic irony'], 0,
       'Does Omar mean what he says?',
       ['Omar has just tripped in front of everyone.', 'He calls himself graceful: the opposite of what happened.',
        'Saying the opposite of what you mean is verbal irony.'],
       '**Verbal irony.** He says the opposite of what he means (a mocking kind, sarcasm).',
       'Verbal irony is always something SAID.',
       passage='After tripping over his own shoelace in front of the whole class, Omar bows and says, '
               '"Graceful as always."')
    qq(Q, 2, 'What kind of irony is this?',
       ['Situational irony', 'Dramatic irony', 'Verbal irony', 'Sarcasm'], 0,
       'Is anything said, or did events turn out backwards?',
       ['Nobody says anything ironic.', 'A traffic-safety teacher is the last person you expect to speed.',
        'An outcome opposite to what you expect is situational irony.'],
       '**Situational irony.** The result is the opposite of what you would expect.',
       'Situational irony is in events, not in words.',
       passage='A driving instructor who teaches traffic safety gets a speeding ticket on the way to '
               'teach the class.')
    qq(Q, 3, 'What kind of irony is this?',
       ['Cosmic irony', 'Verbal irony', 'Dramatic irony', 'Sarcasm'], 0,
       'Who seems to be behind the twist?',
       ['Nobody says anything ironic, so it is not verbal or sarcasm.', 'The reader knows nothing the sailor does not.',
        'Fate seems to play a cruel joke on him.', 'That is cosmic irony, a kind of situational irony.'],
       '**Cosmic irony.** The universe seems to save him only to strike him down.',
       'Cosmic irony feels like fate is laughing.',
       passage='A sailor survives a shipwreck, swims for two days, finally reaches the shore, and is '
               'struck by lightning the moment he stands up on the sand.')
    qq(Q, 3, 'What separates sarcasm from other verbal irony?',
       ['A mocking tone meant to sting', 'Saying the opposite of what you mean',
        'The audience knowing more than the speaker', 'Fate seeming to play a cruel joke'], 0,
       'All verbal irony says the opposite. What does sarcasm add?',
       ['Every kind of verbal irony says the opposite of what is meant.',
        'Sarcasm adds a "mean" or mocking tone.', 'The other two options describe dramatic and cosmic irony.'],
       '**A mocking tone meant to sting.** Sarcasm is verbal irony said with a mocking edge.',
       'All sarcasm is verbal irony; not all verbal irony is sarcasm.')

    # Foreshadowing (writer side only; the reader side is on a card)
    qq(Q, 2, 'What is the writer doing with the extra flashlight?',
       ['Foreshadowing', 'Prediction', 'Flashback', 'Verbal irony'], 0,
       'Who plants the hint: the writer or the reader?',
       ['The flashlight and the gray sky hint that the hike may run late.', 'The writer planted the hint.',
        'A hint the writer plants about what comes later is foreshadowing.'],
       '**Foreshadowing.** The writer plants a hint of trouble ahead.',
       'The writer foreshadows; the reader predicts.',
       passage='Before the hike, Grandma tucked an extra flashlight into Ben’s pack. "Just in case," she '
               'said, glancing at the gray sky.')

    # To Kill a Mockingbird (chapters 1-13 only)
    qq(Q, 1, 'Who narrates To Kill a Mockingbird, and who wrote it?',
       ['Scout Finch narrates; Harper Lee wrote it', 'Harper Lee narrates; Scout Finch wrote it',
        'Atticus Finch narrates; Harper Lee wrote it', 'Jem Finch narrates; Harper Lee wrote it'], 0,
       'The narrator is inside the story; the author is not.',
       ['The author is the real person who wrote the novel: Harper Lee.',
        'The narrator is the character telling it: Scout.', 'Scout is the "I" of the novel.'],
       '**Scout Finch narrates; Harper Lee wrote it.** The author creates the story; the narrator tells it.',
       'An author is a real person; a narrator is a voice inside the book.')
    qq(Q, 2, 'Which point of view is To Kill a Mockingbird told in?',
       ['First person', 'Third person omniscient', 'Third person limited', 'Second person'], 0,
       'Who tells the story, and with which pronoun?',
       ['Scout, a character in the story, tells it.', 'She uses "I" and "we".',
        'A character telling her own story is first person.'],
       '**First person.** Scout narrates her own story, looking back as a grown-up.',
       'First person limits you to what Scout knew and noticed.')

    note = (NOTE_HEAD +
            'Two answers on the key disagree with the guide’s own side notes, and both are on '
            'cards and graded nowhere: the second characterization true/false is keyed FALSE, but '
            'by the guide’s definition of indirect characterization it is TRUE; and for "It was a '
            'dark, stormy night" the key gives Suspense for the writer and Foreshadowing for the reader, '
            'while the side note says the writer foreshadows and the reader predicts. Worth asking her '
            'teacher which the real test expects. The irony definitions are numbered 1, 2, 2, 3 on the '
            'guide, so the key’s 3 and 4 mean the third and fourth. The To Kill a Mockingbird items '
            'stay within chapters 1 to 13.')
    ship(C, Q, 'unit-eng-pc1', 'Pre-Comp Review · Practice Test 1: Literary Elements and Devices',
         'content/eng-pc-1.json',
         'The literary half of the class Pre-Comp study guide: character types, point of view, '
         'characterization, author and narrator, six literary devices, irony and foreshadowing.',
         'This is a whole section of the English Pre-Comp on Tuesday 12/15.',
         [('Tell protagonist, antagonist and foil apart, and judge round/flat and dynamic/static separately', 'source'),
          ('Name any of the five points of view from a short passage', 'source'),
          ('Tell direct from indirect characterization, and both from character dynamics', 'source'),
          ('Match theme, tone, mood, diction, motif and imagery to what they do', 'source'),
          ('Identify dramatic, verbal, situational and cosmic irony in a new example', 'source')],
         note, ('Flip the deck once, saying each answer aloud, then take the test in one sitting.', 20))


# ─────────────────────────────── 2 · Grammar
def test2():
    C, Q = [], []
    card(C, 'Collective nouns',
         "**A collective noun acting as one unit takes a singular verb.**"
         "\n• The team is winning. The committee decides. The jury has reached a verdict."
         "\n• A plain plural is not collective: the musicians play; the teachers HAVE a meeting.",
         hint='One group, one verb: is, has, decides.')
    card(C, 'Subjective and objective pronouns',
         "**Subjective pronouns do the action; objective pronouns receive it.**",
         hint='Is the pronoun doing it or getting it?')
    table(C, {'title': 'Pronoun cases', 'head': ['Case', 'Job', 'Pronouns'],
              'rows': [['Subjective', 'performs the action', 'I, he, she, we, they, who'],
                       ['Objective', 'receives the action', 'me, him, her, us, them, whom']],
              'rowHead': True})
    card(C, 'The cover-up test',
         "**Cover the other person and say the sentence with the pronoun alone.**"
         "\n• “Coach drove Ana and (I / me)” → “Coach drove me.”"
         "\n• “(Me / I) and Ana won” → “I won.”", frm='added')
    card(C, 'Gerund',
         "**A verb + -ing that works only as a noun: a subject or an object.**"
         "\n• Watching the hedgehog curl up in a ball is always a delight."
         "\n• The gerund phrase is the whole subject.")
    card(C, 'Participle',
         "**A verb form that works only as an adjective.**"
         "\n• Past participles end in -ed, -en, -d, -t or -n: the frozen water."
         "\n• Present participles end in -ing: the freezing water.")
    card(C, 'Infinitive',
         "**To + a base verb, working as a noun, an adjective or an adverb.**",
         hint='Ask what the to-phrase is doing in the sentence.')
    table(C, {'title': 'An infinitive’s three jobs (class guide)', 'head': ['Job', 'Example'],
              'rows': [['Noun', 'To play the piano is my next goal.'],
                       ['Adjective', 'I have a plan to play piano for my friends.'],
                       ['Adverb', 'I will practice daily to play better.']],
              'rowHead': True,
              'note': 'An adjective infinitive describes a noun; an adverb infinitive often tells why.'})
    card(C, 'Verbal or verb?',
         "**An -ing word after a helping verb is the main verb, not a verbal.**"
         "\n• \u201cShe is sketching\u201d: sketching is the verb."
         "\n• \u201cShe loves sketching\u201d: sketching is a gerund.", frm='added')
    card(C, 'Nine comma rules',
         "**Commas separate a series, follow an introduction, set off quotes, appositives and names, and more.**")
    table(C, {'title': 'Comma rules (class guide)', 'head': ['Rule', 'Example'],
              'rows': [['Items in a series', 'eggs, flour, and milk'],
                       ['After an introductory phrase or clause', 'After lunch, we left.'],
                       ['To set off a quotation', 'She said, "Wait here."'],
                       ['Before a coordinating conjunction', 'It rained, but we played.'],
                       ['To set off an appositive', 'Max, my cousin, swims.'],
                       ['Between coordinate adjectives', 'a long, dusty road'],
                       ['Direct address', 'Kim, come here.'],
                       ['After a transition word', 'However, we stayed.'],
                       ['In dates and addresses', 'May 7, 1955, in Mesa, Arizona']],
              'rowHead': True})
    card(C, 'Misplaced modifier',
         "**A describing phrase parked next to the wrong word.**"
         "\n• “I petted my cat reading a book” makes the cat the reader."
         "\n• Fix it by moving the phrase next to the word it describes: “Reading a book, I petted my cat.”")
    card(C, 'Dangling modifier',
         "**An opening phrase whose doer is missing from the sentence.**"
         "\n• “Hammering the final nail, the house was completed”: houses do not hammer."
         "\n• Fix it by naming the doer right after the comma.")
    card(C, 'Two model answers to fix',
         "**Moving a dangling phrase to the end does not fix it; naming the doer does.**"
         "\n• “A pillow fell from the car while driving” still has the pillow driving. Better: “While he was driving, a pillow fell from his car.”"
         "\n• For one bee: “I watched the honey bee moving from flower to flower.”",
         frm='added')
    card(C, 'Verb tense consistency',
         "**Keep every verb in one time frame unless the time really changes.**"
         "\n• The sky darkened, a breeze sprang up, and a rumble announced the storm."
         "\n• Not “…and the crowd goes wild” after a string of past-tense verbs.")

    V = lambda *o: list(o)
    # Agreement
    qq(Q, 1, 'Which verb is correct? “The orchestra ___ tuning before the concert.”',
       V('is', 'are', 'were', 'have'), 0,
       'Is the orchestra acting as one group?',
       ['The orchestra is one group acting together.', 'A collective noun acting as one unit is singular.',
        'Singular, present: is.'],
       '**is.** One orchestra, one singular verb.', 'Swap in "it": it is tuning.')
    qq(Q, 2, 'Which verb is correct? “The committee ___ its decision every Friday.”',
       V('announces', 'announce', 'are announcing', 'have announced'), 0,
       'Look at the pronoun later in the sentence.',
       ['"Its decision" shows the committee is treated as one unit.', 'One unit takes a singular verb.',
        'Singular present: announces.'],
       '**announces.** The committee acts as one, and "its" confirms it.',
       'Keep the verb and the pronoun matching: announces... its.')
    qq(Q, 2, 'Which verb is correct? “The band ___ its new song at every show this month.”',
       V('plays', 'play', 'are playing', 'have played'), 0,
       'One band or many players?',
       ['"Its new song" treats the band as one unit.', 'A singular unit takes a singular verb.',
        'Singular present: plays.'],
       '**plays.** The band is one unit here, so the verb is singular.',
       '"The musicians play" is plural because musicians is not a collective noun.')
    qq(Q, 3, 'Why does “The flock ___ south every fall” take “flies” while “The geese '
             '___ south every fall” takes “fly”?',
       ['Flock is one unit; geese is a plain plural', 'Flock is a plain plural; geese is one unit',
        'Either verb works with either subject', 'The season decides which verb is correct'], 0,
       'Which word names one group, and which names many birds?',
       ['"Flock" names one group: a collective noun.', 'One group acting together takes "flies".',
        '"Geese" is just the plural of goose.', 'A plural subject takes "fly".'],
       '**Flock is one unit; geese is a plain plural.** Same birds, different subjects.',
       'Only a word that names a group is collective.')

    # Pronouns
    qq(Q, 1, 'Which pronoun is correct? “Coach drove Ana and ___ to the tournament.”',
       V('me', 'I', 'myself', 'mine'), 0,
       'Cover "Ana and" and say it again.',
       ['Cover the other person: "Coach drove ___."', 'The pronoun receives the action of "drove".',
        'A receiver takes the objective case: me.'],
       '**me.** "Coach drove me" sounds right, so "Ana and me" is right.',
       'The cover-up test settles almost every pair.')
    qq(Q, 2, 'Which pronoun is correct? “Ana and ___ finished the relay first.”',
       V('I', 'me', 'myself', 'mine'), 0,
       'Cover "Ana and" and say it again.',
       ['Cover the other person: "___ finished the relay first."', 'The pronoun does the finishing.',
        'A doer takes the subjective case: I.'],
       '**I.** "I finished the relay first," so "Ana and I finished".',
       'Subject = I, he, she, we, they.')
    qq(Q, 3, 'In “She handed him the map,” which pronoun is objective, and why?',
       ['him, because he receives the action', 'She, because she does the action',
        'him, because he does the action', 'She, because she receives the action'], 0,
       'Who hands, and who is handed to?',
       ['"She" does the handing: subjective.', '"Him" gets the map: he receives the action.',
        'A receiver is objective.'],
       '**him, because he receives the action.** "She" performs it; "him" receives it.',
       'Doer = subjective, receiver = objective.')

    # Verbals
    VB = ['Gerund', 'Participle', 'Infinitive', 'Verb']
    qq(Q, 1, 'In “Kayla loves sketching old bridges,” what kind of verbal is “sketching”?',
       VB, 0, 'What does Kayla love? Is that a thing or a description?',
       ['"Sketching old bridges" is what Kayla loves.', 'It names a thing: it works as a noun (the object).',
        'An -ing word working as a noun is a gerund.'],
       '**Gerund.** "Sketching" names the activity she loves, so it works as a noun.',
       'If you can swap in "it" (Kayla loves it), the -ing word is a gerund.')
    qq(Q, 1, 'In “The howling wind kept us awake,” what kind of verbal is “howling”?',
       ['Participle', 'Gerund', 'Infinitive', 'Verb'], 0, 'Does "howling" name something or describe something?',
       ['"Howling" tells which wind.', 'It describes a noun, so it works as an adjective.',
        'A verb form used as an adjective is a participle.'],
       '**Participle.** "Howling" describes the wind, so it is a present participle.',
       'Gerund = noun; participle = adjective.')
    qq(Q, 2, 'In “Her plan was to paint the fence by noon,” what kind of verbal is “to paint”?',
       ['Infinitive', 'Gerund', 'Participle', 'Verb'], 0, 'Look at the first word of the phrase.',
       ['"To" + the base verb "paint".', 'It renames "plan", so it works as a noun.',
        'To + a base verb is an infinitive.'],
       '**Infinitive.** "To paint" is to + a base verb, here working as a noun.',
       '"To" before a noun ("to the store") is a preposition, not an infinitive.')
    qq(Q, 2, 'In “The repaired bike leaned against the fence,” what is “repaired”?',
       ['Past participle', 'Present participle', 'Gerund', 'Infinitive'], 0,
       'Check the ending, then check the job.',
       ['"Repaired" describes the bike: an adjective job.', 'It ends in -ed.',
        'An -ed verb form used as an adjective is a past participle.'],
       '**Past participle.** It ends in -ed and describes the bike.',
       'Past participles end in -ed, -en, -d, -t or -n.')
    qq(Q, 3, 'In “Leo practiced every night to win the regional final,” what part of speech is '
             'the infinitive “to win” acting as?',
       V('Adverb', 'Noun', 'Adjective', 'Verb'), 0,
       'Does it name a thing, describe a noun, or tell why?',
       ['"To win the regional final" tells WHY Leo practiced.', 'It modifies the verb "practiced".',
        'A word that modifies a verb is an adverb.'],
       '**Adverb.** The infinitive explains why he practiced, so it modifies the verb.',
       'An infinitive that answers "why?" is usually an adverb.')

    # Commas
    qq(Q, 1, 'Which sentence punctuates the date correctly?',
       ['The bridge opened on June 4, 1998, and closed in 2019.',
        'The bridge opened on June 4 1998, and closed in 2019.',
        'The bridge opened on June, 4 1998 and closed in 2019.',
        'The bridge opened, on June 4 1998 and closed in 2019.'], 0,
       'A full date in the middle of a sentence needs two commas.',
       ['The year is set off from the day: June 4, 1998.', 'Mid-sentence, a comma also follows the year.',
        'No comma belongs between the month and the day.'],
       '**The bridge opened on June 4, 1998, and closed in 2019.** The year is set off on both sides.',
       'Day, then comma, then year, then comma if the sentence goes on.')
    qq(Q, 2, 'Why does “Pepper, our neighbor’s beagle, howls at every siren” need two commas?',
       ['They set off an appositive renaming Pepper', 'They separate the items in a series',
        'They mark a direct address to Pepper', 'They follow an introductory phrase'], 0,
       'What does "our neighbor’s beagle" do for "Pepper"?',
       ['"Our neighbor’s beagle" renames Pepper.', 'A phrase that renames a noun is an appositive.',
        'Nobody is speaking TO Pepper, so it is not direct address.',
        'An appositive is set off by commas on both sides.'],
       '**They set off an appositive renaming Pepper.** The phrase renames the dog.',
       'Direct address is someone being spoken to; an appositive just renames.')
    qq(Q, 2, 'Which comma rule explains the comma in “Malik, please pass the salt”?',
       ['Direct address', 'Appositive', 'Introductory phrase', 'Coordinate adjectives'], 0,
       'Is someone being spoken to?',
       ['The speaker is talking TO Malik.', 'A name of someone spoken to is set off with a comma.',
        'That is the direct-address rule.'],
       '**Direct address.** Malik is the person being spoken to.',
       'The name can sit at the start, middle or end; it always gets a comma.')
    qq(Q, 2, 'Which sentence punctuates the transition word correctly?',
       ['However, the museum was closed on Monday.', 'However the museum, was closed on Monday.',
        'However the museum was closed, on Monday.', 'However the museum was, closed on Monday.'], 0,
       'Where does the transition end?',
       ['"However" is a transition word.', 'A transition at the start is set off with a comma.',
        'No other comma is needed.'],
       '**However, the museum was closed on Monday.** The transition is separated from the sentence.',
       'Therefore, however, meanwhile and finally all take the comma.')
    qq(Q, 3, 'Where do commas belong in “The tired hungry hikers reached camp at dusk”?',
       ['Only between tired and hungry', 'Between hungry and hikers too',
        'After hikers and after camp', 'Nowhere in the whole sentence'], 0,
       'Can you swap the two adjectives, or put "and" between them?',
       ['"Tired and hungry hikers" makes sense, and so does "hungry, tired hikers".',
        'So tired and hungry are coordinate adjectives: a comma goes between them.',
        'Never put a comma between the last adjective and its noun.'],
       '**Only between tired and hungry.** Coordinate adjectives take a comma; the noun does not.',
       'The "and" test: if "and" fits, so does the comma.')

    # Modifiers
    qq(Q, 2, 'Which sentence fixes the misplaced modifier in “I found a gold ring walking along the beach”?',
       ['Walking along the beach, I found a gold ring.', 'I found a gold ring, walking along the beach.',
        'A gold ring walking along the beach was found.', 'I walking along the beach found a gold ring.'], 0,
       'Who was walking? Put that word right next to the phrase.',
       ['As written, the ring seems to be walking.', 'The person walking is "I".',
        'Move the phrase so it sits right beside "I".'],
       '**Walking along the beach, I found a gold ring.** The phrase now sits next to the walker.',
       'A modifier describes the nearest word, so park it next to the right one.')
    qq(Q, 2, 'What is wrong with “The waiter served cake to the guests covered in sprinkles”?',
       ['The guests seem covered in sprinkles', 'The cake seems to serve the guests',
        'The waiter seems covered in sprinkles', 'It is missing a main verb entirely'], 0,
       'Which noun does "covered in sprinkles" sit beside?',
       ['The phrase sits right after "guests".', 'So it seems to describe the guests.',
        'It should describe the cake: "served sprinkle-covered cake to the guests".'],
       '**The guests seem covered in sprinkles.** The modifier is parked next to the wrong noun.',
       'Read the sentence literally; the silly picture finds the error.')
    qq(Q, 2, 'Which revision fixes the dangling modifier in “Climbing the stairs, the backpack felt '
             'heavier with every step”?',
       ['Climbing the stairs, Rosa felt her backpack grow heavier.',
        'Climbing the stairs, the backpack grew heavier for Rosa.',
        'The backpack, climbing the stairs, felt much heavier.',
        'Climbing the stairs the backpack felt heavier and heavier.'], 0,
       'A backpack cannot climb. Who can?',
       ['The opening phrase needs a doer right after the comma.', 'Only a person can climb stairs.',
        'Name the climber: Rosa.'],
       '**Climbing the stairs, Rosa felt her backpack grow heavier.** The climber now follows the comma.',
       'Fix a dangling modifier by naming who did the action.')
    qq(Q, 3, 'What makes “After finishing the test, the room felt quieter” a dangling modifier?',
       ['Nobody in the sentence could have finished the test', 'The room sits too far from the opening phrase',
        'It needs another comma after the word test', 'The verb felt is in the wrong tense here'], 0,
       'Who finished the test?',
       ['The opening phrase describes someone finishing a test.', 'The word after the comma is "room".',
        'A room cannot finish a test, and no person is named.', 'The doer is missing: it dangles.'],
       '**Nobody in the sentence could have finished the test.** The doer is missing.',
       'Fix: "After finishing the test, I noticed the room felt quieter."')

    # Tense
    qq(Q, 1, 'Which verb keeps the tense consistent? “The bell rang, the doors opened, and the '
             'students ___ into the hall.”',
       V('poured', 'pour', 'pours', 'will pour'), 0, 'What tense are "rang" and "opened"?',
       ['"Rang" and "opened" are past tense.', 'The last verb should match.', 'Past tense: poured.'],
       '**poured.** All three actions happen in the past.', 'Match the tense the sentence starts in.')
    qq(Q, 2, 'Which sentence keeps its verbs in one tense?',
       ['She opened the oven and pulled out the bread.', 'She opened the oven and pulls out the bread.',
        'She opens the oven and pulled out the bread.', 'She will open the oven and pulled out the bread.'], 0,
       'Check both verbs in each sentence.',
       ['"Opened ... pulled" are both past.', 'Every other choice mixes two tenses.',
        'One time frame, one tense.'],
       '**She opened the oven and pulled out the bread.** Both verbs are past tense.',
       'Underline every verb and check they agree in time.')
    qq(Q, 3, 'In “The goalie dove, the ball hits the post, and the crowd groaned,” which verb '
             'breaks the tense, and what should it be?',
       ['hits; it should be hit', 'dove; it should be dives', 'groaned; it should be groans',
        'hits; it should be hitting'], 0,
       'Two verbs agree. Which one is the odd one out?',
       ['"Dove" and "groaned" are past tense.', '"Hits" is present: the odd one out.',
        'The past tense of hit is hit.'],
       '**hits; it should be hit.** "The goalie dove, the ball hit the post, and the crowd groaned."',
       'Change the odd verb, not the two that agree.')

    note = (NOTE_HEAD +
            'Several model answers on the key’s grammar pages read wrong, so each is taught on a '
            'card and graded nowhere: "The teachers (has / have)" is keyed "has", but teachers is a '
            'plain plural and takes "have"; misplaced-modifier #1 is rewritten as "honey bees, who '
            'moved" (one bee became several, and "who" for a bee); #4 is rewritten as "A pillow fell '
            '... while driving", which still has the pillow driving; comma #1 misses the commas in '
            '"huge, colorful, and ugly"; and comma #4 misses the comma before the appositive "Charm, '
            'another fashion journal". "The jury (has / have)" is left unmarked on the key; it is "has".')
    ship(C, Q, 'unit-eng-pc2', 'Pre-Comp Review · Practice Test 2: Grammar', 'content/eng-pc-2.json',
         'The grammar half of the class Pre-Comp study guide: collective nouns, pronoun case, verbals, '
         'the nine comma rules, misplaced and dangling modifiers, and verb tense.',
         'Grammar corrections are a full section of the English Pre-Comp on Tuesday 12/15.',
         [('Choose a singular verb for a collective noun and a plural one for a plain plural', 'source'),
          ('Choose subjective or objective pronouns by asking who does the action', 'source'),
          ('Name a gerund, participle or infinitive, and an infinitive’s job', 'source'),
          ('Place commas by the nine rules on the guide', 'source'),
          ('Repair misplaced and dangling modifiers and tense shifts', 'source')],
         note, ('Flip the deck once, then take the test. Fix each wrong answer out loud.', 20),
         tkam_safe=False)


# ─────────────────────────────── 3 · Reading, writing and figurative language
def test3():
    C, Q = [], []
    card(C, 'Inference',
         "**An educated guess built from clues in the text plus what you already know.**"
         "\n• It needs a logical basis: no clues, no inference."
         "\n• Reading reviews to borrow someone else’s meaning is not inferring.")
    card(C, 'Annotating',
         "**Highlight or underline what matters, then write why it matters.**"
         "\n• Note-taking recaps; annotating makes you think critically and respond."
         "\n• Annotations are useful for reading and for class discussion.")
    card(C, 'Inferring a theme',
         "**Build a theme from the story’s own details, never from an online summary.**"
         "\n• Apply the characters’ lessons to real life."
         "\n• Notice the idea the writer returns to most."
         "\n• Weigh details the writer states and hints at.")
    card(C, 'Expository and persuasive writing',
         "**Expository writing presents or explains; persuasive writing tries to convince.**"
         "\n• A literary analysis is a kind of expository writing.")
    card(C, 'The five steps of writing',
         "**Pre-write, research, draft, revise, finalize.**", frm='added',
         hint='Plan, gather, write, fix, polish.')
    table(C, {'title': 'The writing process', 'head': ['Step', 'What happens (class guide)'],
              'rows': [['1 Pre-write', 'brainstorm, map ideas'],
                       ['2 Research', 'find evidence-based support for the main ideas'],
                       ['3 Draft', 'the first write-up'],
                       ['4 Revise', 'make corrections, add support, peer review'],
                       ['5 Finalize', 'follow conventions, use feedback, proofread']],
              'rowHead': True,
              'note': 'The key leaves the order blank; this order follows the step descriptions.'})
    card(C, 'Six traits of quality writing',
         "**Ideas, organization, voice, word choice, sentence fluency and conventions.**"
         "\n• Peer editing is NOT a trait: the writer does the six traits."
         "\n• The guide words this item backwards (“not ... except”); the answer is peer editing.")
    card(C, 'Reliable sources',
         "**Academic, peer-reviewed and current, not something anyone can post or edit.**"
         "\n• An encyclopedia beats Google, Wikipedia or a friend’s paper."
         "\n• A recent scientific journal beats a travel magazine, an influencer’s blog or an old industry journal.")
    card(C, 'Body paragraph',
         "**Topic sentence, context, quoted evidence with citations, supporting data, and a concluding or transition sentence.**"
         "\n• A hook belongs in the introduction, not a body paragraph.")
    card(C, 'Literary analysis',
         "**Write about the story’s craft: theme, tone and mood, figurative language.**"
         "\n• Never what your friends thought of it.")
    card(C, 'Figurative language',
         "**Nine devices on the class list, each a different way of saying more than the literal words.**")
    table(C, {'title': 'The class list, with the guide’s examples', 'head': ['Device', 'Example'],
              'rows': [['Personification', 'The wind carried the soft promise of a better tomorrow.'],
                       ['Synecdoche', '...another wave of boots headed our way.'],
                       ['Simile', 'I wandered lonely as a cloud...'],
                       ['Metaphor', 'All the world’s a stage...'],
                       ['Hyperbole', 'rain had been falling since the beginning of the 16th century'],
                       ['Understatement', '"Toto, I’ve a feeling we’re not in Kansas anymore."'],
                       ['Onomatopoeia', '...with a deafening crash landed flat on the floor.'],
                       ['Symbolism', 'Atticus shooting the mad dog stands for something greater.'],
                       ['Euphemism', 'a softer word for something harsh: "passed away"']],
              'rowHead': True})
    card(C, 'Hyperbole or understatement',
         "**Hyperbole blows a thing up; understatement shrinks it.**"
         "\n• “A million pages of homework” is hyperbole."
         "\n• “A bit of a puddle” for a flood is understatement.", frm='added')
    card(C, 'Reliable and unreliable narrators',
         "**A reliable narrator can be trusted; an unreliable one leaves you doubting what you are told.**")

    FIG = ['Simile', 'Metaphor', 'Personification', 'Hyperbole', 'Understatement', 'Synecdoche',
           'Onomatopoeia', 'Euphemism']
    def fig(lv, line, right, others, steps, main, tip):
        qq(Q, lv, 'Which kind of figurative language is in this line?', [right] + others, 0,
           'Ask what the line does: compare, exaggerate, shrink, give life, stand in, or make a sound.',
           steps, main, tip, passage=line)
    fig(1, 'Her laugh rang out like a tray of silverware hitting the floor.', 'Simile',
        ['Metaphor', 'Hyperbole', 'Onomatopoeia'],
        ['The laugh is compared to dropped silverware.', 'The comparison uses "like".',
         'A comparison using like or as is a simile.'],
        '**Simile.** "Like" signals a direct comparison.', 'Like or as = simile.')
    fig(1, 'My little brother is a tornado in socks.', 'Metaphor',
        ['Simile', 'Personification', 'Synecdoche'],
        ['The brother is called a tornado.', 'There is no "like" or "as".',
         'Saying one thing IS another is a metaphor.'],
        '**Metaphor.** He is said to BE a tornado, with no "like" or "as".', 'Metaphor = "is", simile = "like".')
    fig(1, 'The old staircase grumbled about every visitor.', 'Personification',
        ['Simile', 'Understatement', 'Euphemism'],
        ['Staircases cannot grumble or have opinions.', 'A human action is given to an object.',
         'That is personification.'],
        '**Personification.** The staircase is given a human habit.', 'Ask: can this thing really do that?')
    fig(1, 'This backpack weighs about a thousand pounds.', 'Hyperbole',
        ['Understatement', 'Metaphor', 'Euphemism'],
        ['No backpack weighs a thousand pounds.', 'The weight is wildly exaggerated.',
         'Deliberate exaggeration is hyperbole.'],
        '**Hyperbole.** The weight is exaggerated for effect.', 'Hyperbole is too big to be true on purpose.')
    fig(2, 'After the hurricane flattened half the town, the mayor told reporters, "We’ve had a bit of '
           'a breezy week."', 'Understatement', ['Hyperbole', 'Simile', 'Onomatopoeia'],
        ['A hurricane is far worse than "breezy".', 'The mayor makes it sound much smaller than it was.',
         'Making something sound smaller is understatement.'],
        '**Understatement.** "A bit breezy" shrinks a disaster.', 'Understatement is the opposite of hyperbole.')
    fig(2, 'On her sixteenth birthday, Maria proudly showed off her first set of wheels.', 'Synecdoche',
        ['Personification', 'Hyperbole', 'Simile'],
        ['"Wheels" means the whole car.', 'A part stands for the whole.', 'That is synecdoche.'],
        '**Synecdoche.** The wheels stand for the entire car.', 'Hands for workers, boots for soldiers, wheels for a car.')
    fig(1, 'Splat. The water balloon burst against the window.', 'Onomatopoeia',
        ['Personification', 'Simile', 'Understatement'],
        ['"Splat" imitates the sound of the balloon.', 'A word that sounds like what it names is onomatopoeia.'
         , 'Nothing is compared or given human traits.'],
        '**Onomatopoeia.** "Splat" sounds like the noise it describes.', 'Crash, buzz, splat, hiss.')
    fig(2, 'The vet gently told us our old cat had "crossed the rainbow bridge."', 'Euphemism',
        ['Hyperbole', 'Onomatopoeia', 'Simile'],
        ['The cat has died.', 'The vet chooses a soft, kind phrase for a harsh fact.',
         'A gentle phrase for something unpleasant is a euphemism.'],
        '**Euphemism.** A soft phrase stands in for the harsh word "died".', 'Euphemisms soften; they never exaggerate.')
    qq(Q, 2, 'What is the compass doing in this story?',
       ['Symbolism: it stands for guidance', 'Hyperbole: it exaggerates her guidance',
        'Simile: it is compared to guidance', 'Personification: it is given a voice'], 0,
       'Is the compass just an object, or does it mean more?',
       ['She reaches for it whenever she feels lost about what to do.', 'It points her the right way in life, not on a map.',
        'An object that stands for an idea is a symbol.'],
       '**Symbolism: it stands for guidance.** The compass means her grandmother’s guidance.',
       'A symbol is real in the story AND means something more.',
       passage='Mia keeps her late grandmother’s compass on her desk. Whenever she cannot decide what '
               'to do, she holds it until she feels steady again.')
    qq(Q, 3, 'Which line is understatement rather than hyperbole?',
       ['Climbing that mountain was a nice little walk.', 'I have climbed that mountain a million times.',
        'That mountain must touch the edge of space.', 'The climb took about a hundred years.'], 0,
       'Which line makes a hard climb sound SMALLER?',
       ['A million times, the edge of space and a hundred years all blow things up: hyperbole.',
        '"A nice little walk" shrinks a mountain climb.', 'Shrinking is understatement.'],
       '**Climbing that mountain was a nice little walk.** It makes a huge climb sound tiny.',
       'Big = hyperbole. Small = understatement.')

    # Reading comprehension
    qq(Q, 2, 'What can a reader most reasonably infer?',
       ['Maya just came in out of the rain', 'Maya forgot her umbrella today',
        'Maya enjoys walking through mud', 'Maya is starting to get the flu'], 0,
       'Which guess do ALL the clues support?',
       ['A dripping umbrella means she had it, and it was raining.', 'Muddy shoes and shivering fit a wet walk.',
        'Nothing points to enjoying mud or being sick.', 'The best inference uses every clue.'],
       '**Maya just came in out of the rain.** Every clue supports it, and the umbrella rules out forgetting it.',
       'An inference must have a logical basis in the text.',
       passage='Maya’s umbrella dripped by the door, her shoes left muddy prints across the hall, and '
               'she was still shivering when she sat down.')
    qq(Q, 1, 'What does every sound inference need?',
       ['A logical basis in clues from the text', 'A summary of the story written by others',
        'A guess that needs no evidence at all', 'The author stating the answer outright'], 0,
       'What separates an inference from a wild guess?',
       ['An inference is an educated guess.', 'It is built on clues in the text plus what you know.',
        'If the author states it, you are not inferring.'],
       '**A logical basis in clues from the text.** No clues, no inference.',
       'Point to the line that made you think it.')
    qq(Q, 2, 'Which is NOT a sound way to work out a story’s theme?',
       ['Reading a website’s summary of the story', 'Asking what lesson the main character learns',
        'Noticing the idea the story keeps returning to', 'Weighing details the writer states or hints at'], 0,
       'Which one skips your own reading?',
       ['Lessons, repeated ideas and details all come from the story itself.',
        'A summary online is someone else’s reading.', 'That skips the inference entirely.'],
       '**Reading a website’s summary of the story.** A theme is inferred from the story’s own details.',
       'The guide’s version: reading wikis online is not inferring.')
    qq(Q, 1, 'What are the two steps of annotating a text?',
       ['Mark key details, then write why they matter', 'Read the text, then picture the key details',
        'Copy the text, then summarize every page', 'Highlight every line, then reread it twice'], 0,
       'Annotating has a marking step and a writing step.',
       ['First highlight or underline what is important.', 'Then write a note explaining why it matters.',
        'Picturing or rereading alone is not annotating.'],
       '**Mark key details, then write why they matter.** Both halves are needed.',
       'A highlight with no note is only half an annotation.')
    qq(Q, 2, 'What separates annotating from ordinary note-taking?',
       ['Annotating makes you respond and think critically', 'Annotating copies the content down word for word',
        'Note-taking always uses less paper than annotating', 'Note-taking means writing questions about it'], 0,
       'Which one asks more of your thinking?',
       ['Note-taking recaps the content.', 'Annotating asks you to react, question and explain.',
        'That critical response is the difference.'],
       '**Annotating makes you respond and think critically.** Note-taking only recaps.',
       'Annotations are also ready-made points for class discussion.')

    # Writing tools
    WT = ['Expository writing', 'Persuasive writing', 'Narrative writing', 'Reflective writing']
    qq(Q, 1, 'A pamphlet explains, step by step, how bees turn nectar into honey. What kind of writing is it?',
       WT, 0, 'Is it telling a story, arguing, or informing?',
       ['It gives information.', 'It does not argue for anything or tell a story.',
        'Writing that presents or explains information is expository.'],
       '**Expository writing.** It explains how something works.', 'Expository = explain.')
    qq(Q, 2, 'A letter to the city council argues that the park needs a new playground. What kind of '
             'writing is it?',
       ['Persuasive writing', 'Expository writing', 'Narrative writing', 'Reflective writing'], 0,
       'What does the letter want the council to do?',
       ['The letter wants the council to act.', 'It argues for one side.',
        'Writing that tries to convince is persuasive.'],
       '**Persuasive writing.** It tries to convince the council.', 'Persuasive = convince.')
    qq(Q, 2, 'Put these steps of the writing process in order.',
       ['Research evidence for the main ideas', 'Write a first draft', 'Revise with peer feedback',
        'Finalize and proofread'], 0,
       'You cannot fix what you have not written yet.',
       ['After brainstorming, research gathers support.', 'Then write the first draft.',
        'Revise it with feedback.', 'Finalize: conventions and proofreading come last.'],
       '**Research, draft, revise, finalize.** Pre-writing comes before all four.',
       'Plan, gather, write, fix, polish.', kind='order')
    qq(Q, 2, 'Which of these is NOT one of the six traits of quality writing?',
       ['Peer editing', 'Sentence fluency', 'Voice', 'Organization'], 0,
       'The six traits are things the WRITER builds into the writing.',
       ['Ideas, organization, voice, word choice, sentence fluency and conventions are the six.',
        'Peer editing is something other people do.', 'So it is not a trait.'],
       '**Peer editing.** It is a step in revising, not a quality of the writing.',
       'Six traits: ideas, organization, voice, word choice, fluency, conventions.')
    qq(Q, 2, 'You are writing a report on coral reefs. Which source is the most reliable?',
       ['A marine-science journal article from last year', 'A travel blog from a diver’s vacation',
        'A cruise company’s ad for reef tours', 'A marine-industry newsletter from 2004'], 0,
       'Look for academic, peer-reviewed and current.',
       ['A blog is one person’s opinion.', 'An ad is trying to sell you something.',
        'A 2004 newsletter is out of date.', 'A recent science journal is academic and current.'],
       '**A marine-science journal article from last year.** Academic, reviewed and recent.',
       'Ask who wrote it, why, and when.')
    qq(Q, 3, 'Which of these belongs in an introduction rather than a body paragraph?',
       ['A hook to grab the reader', 'A topic sentence for the point', 'Quoted evidence with a citation',
        'A sentence that transitions on'], 0,
       'Which one opens the whole essay?',
       ['Topic sentences, evidence and transitions all build a body paragraph.',
        'A hook grabs the reader at the very start.', 'So the hook belongs in the introduction.'],
       '**A hook to grab the reader.** Body paragraphs prove a point; the hook opens the essay.',
       'Body paragraph: topic, context, quotes, data, conclusion.')
    qq(Q, 3, 'Which topic does NOT belong in a literary analysis of a short story?',
       ['How popular it is with your friends', 'The theme the ending makes clear',
        'How its diction sets the tone', 'The imagery its similes create'], 0,
       'An analysis studies how the story works.',
       ['Theme, tone and imagery are the writer’s craft.', 'Popularity with friends is not evidence about the story.',
        'It does not belong.'],
       '**How popular it is with your friends.** A literary analysis studies craft, not opinion polls.',
       'Analyze the text, not its fans.')

    # Narrators and To Kill a Mockingbird (chapters 1-13 only)
    qq(Q, 2, 'What kind of narrator is she?',
       ['Unreliable narrator', 'Omniscient narrator', 'Objective narrator', 'Second-person narrator'], 0,
       'Do her words and her actions match?',
       ['She claims she is never scared.', 'Then she describes hiding during every storm.',
        'Her own story contradicts her claim, so you cannot fully trust her.'],
       '**Unreliable narrator.** What she tells you and what she shows you do not match.',
       'An unreliable narrator makes the reader a detective.',
       passage='"I am never scared of anything," the narrator tells us. In the next paragraph she describes '
               'hiding in the hall closet with a flashlight every time it thunders.')
    qq(Q, 3, 'A reader argues that Atticus shooting the rabid dog in chapter 10 of To Kill a Mockingbird '
             'points to a larger danger the town must face, and to the person willing to face it. What is '
             'the reader treating the scene as?',
       ['Symbolism', 'Hyperbole', 'Understatement', 'Onomatopoeia'], 0,
       'Is the scene exaggerated, shrunk, a sound, or a sign of something bigger?',
       ['The dog and the shot are real events in the story.', 'The reader says they also stand for something bigger.',
        'An event that stands for a larger idea is a symbol.'],
       '**Symbolism.** The mad-dog scene is read as a sign of something greater.',
       'The class guide lists this scene under symbolism.')

    note = (NOTE_HEAD +
            'The writing-process order is left blank on the key; the order taught here (pre-write, '
            'research, draft, revise, finalize) is ours, read from the five step descriptions, so it is '
            'worth confirming with her teacher. The six-traits item is worded backwards on the guide '
            '("not ... except"), but the key’s answer, peer editing, is right. The figurative-language '
            'table uses the guide’s own example lines on a card only; every graded line is new. '
            'The To Kill a Mockingbird items stay within chapters 1 to 13.')
    ship(C, Q, 'unit-eng-pc3', 'Pre-Comp Review · Practice Test 3: Reading, Writing and Figurative Language',
         'content/eng-pc-3.json',
         'The reading and writing half of the class Pre-Comp study guide: inference, annotation, '
         'expository and persuasive writing, the writing process, the six traits, reliable sources, '
         'paragraph structure, literary analysis and figurative language.',
         'Reading comprehension and writing tools are both sections of the English Pre-Comp on Tuesday 12/15.',
         [('Name nine kinds of figurative language from a new line', 'source'),
          ('Make an inference with a logical basis, and tell annotating from note-taking', 'source'),
          ('Tell expository from persuasive writing and order the writing steps', 'source'),
          ('Pick the reliable source and the parts of a body paragraph', 'source')],
         note, ('Flip the deck once, then take the test in one sitting.', 20))


if __name__ == '__main__':
    test1(); test2(); test3()
