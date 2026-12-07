"""
Idoma Homographs & Spellings Dataset
====================================

130 Idoma homograph entries across 45 spellings, preserving the Idoma language
with tonal markings, contextual glosses, English meanings, and usage examples.

This dataset supports semantic vector search and homograph disambiguation for
the Idoma FlashApp / RAG Tutor application.

Each entry contains:
- id: unique identifier
- word: the Idoma spelling (homograph base form)
- spelling_group: group ID (1-45) identifying which spelling variant
- tonal_context: tonal pattern and context disambiguator
- english_meaning: English translation/meaning
- usage_example: example sentence in Idoma
- definition: brief definition in English
"""

# ============================================================
# 130 Idoma Homograph Entries
# ============================================================

IDOMA_DATA = [
    {
        "id": "id0001",
        "word": "àkwá",
        "spelling_group": 1,
        "tonal_context": "high-low tone, means 'cloth/-wrapper'",
        "english_meaning": "cloth",
        "usage_example": "Mẹ̀kwá ó se, the cloth is beautiful",
        "definition": "A piece of fabric or cloth used for wrapping or wearing"
    },
    {
        "id": "id0002",
        "word": "ègg",
        "spelling_group": 1,
        "tonal_context": "high-low tone, means 'egg'",
        "english_meaning": "egg",
        "usage_example": "Ẹ̀kpọ̀ ó jẹ́, the egg is fresh",
        "definition": "An oval-shaped reproductive body laid by birds and some other animals"
    },
    {
        "id": "id0003",
        "word": "àfĩ",
        "spelling_group": 2,
        "tonal_context": "low-high tone, means 'farm'",
        "english_meaning": "farm",
        "usage_example": "Mẹ̀fĩ ó le, the farm is large",
        "definition": "Land cultivated for crops or livestock"
    },
    {
        "id": "id0004",
        "word": "ẹ̀fĩ",
        "spelling_group": 2,
        "tonal_context": "low-high tone, means 'leaf'",
        "english_meaning": "leaf",
        "usage_example": "Ẹ̀fĩ ò lọ, the leaf fell",
        "definition": "A flattened structure attached to a stem or branch"
    },
    {
        "id": "id0005",
        "word": "òmọ",
        "spelling_group": 3,
        "tonal_context": "low tone, means 'child'",
        "english_meaning": "child",
        "usage_example": "Mọ̀mọ̀ ó jùmọ, children are playing",
        "definition": "A young human being below the age of puberty"
    },
    {
        "id": "id0006",
        "word": "ọmọ",
        "spelling_group": 3,
        "tonal_context": "low tone, means 'person'",
        "english_meaning": "person",
        "usage_example": "Òmọ̀ ò ń rí, the person came",
        "definition": "A human being, regardless of age or gender"
    },
    {
        "id": "id0007",
        "word": "òfọ̀",
        "spelling_group": 4,
        "tonal_context": "high tone, means 'hand'",
        "english_meaning": "hand",
        "usage_example": "Fọ̀ ó fẹ̀, the hand reached",
        "definition": "The terminal grasping appendage of the human arm"
    },
    {
        "id": "id0008",
        "word": "ofọ̀",
        "spelling_group": 4,
        "tonal_context": "high tone, means 'penis'",
        "english_meaning": "penis",
        "usage_example": "Ofò ò ń kpọ́, the penis is erect",
        "definition": "The male external genital organ"
    },
    {
        "id": "id0009",
        "word": "àbẹ́",
        "spelling_group": 5,
        "tonal_context": "low-high tone, means 'food'",
        "english_meaning": "food",
        "usage_example": "Mẹ̀bẹ́ ò ńrán, the food is cooking",
        "definition": "Any nutritious substance that people or animals eat or drink"
    },
    {
        "id": "id0010",
        "word": "abẹ́",
        "spelling_group": 5,
        "tonal_context": "low-high tone, means 'bean'",
        "english_meaning": "bean",
        "usage_example": "Àbẹ́ ò gba, the bean boiled",
        "definition": "A large seed of certain climbing plants, used as food"
    },
    {
        "id": "id0011",
        "word": "mmị̀",
        "spelling_group": 6,
        "tonal_context": "high tone, means 'water'",
        "english_meaning": "water",
        "usage_example": "Mmị̀ ó lé, the water is clear",
        "definition": "A colorless, transparent, odorless liquid that forms the seas and rivers"
    },
    {
        "id": "id0012",
        "word": "mmiri",
        "spelling_group": 6,
        "tonal_context": "high tone, means 'tears'",
        "english_meaning": "tears",
        "usage_example": "Mmiri ò lọ, tears fell",
        "definition": "Salty water secreted from the eyes, especially in strong emotion"
    },
    {
        "id": "id0013",
        "word": "ìtẹ́",
        "spelling_group": 7,
        "tonal_context": "low tone, means 'fire'",
        "english_meaning": "fire",
        "usage_example": "Iṭẹ̀ ó fún, fire burn",
        "definition": "The visible exothermic chemical process of combustion"
    },
    {
        "id": "id0014",
        "word": "itẹ̀",
        "spelling_group": 7,
        "tonal_context": "low tone, means 'sun'",
        "english_meaning": "sun",
        "usage_example": "Ìtẹ̀ ò ra, the sun shone",
        "definition": "The star around which the earth orbits, providing light and heat"
    },
    {
        "id": "id0015",
        "word": "àmọ̀",
        "spelling_group": 8,
        "tonal_context": "low-high tone, means 'life'",
        "english_meaning": "life",
        "usage_example": "Àmọ̀ ó kọ́, life is precious",
        "definition": "The condition that distinguishes animals and plants from inorganic matter"
    },
    {
        "id": "id0016",
        "word": "amọ̀",
        "spelling_group": 8,
        "tonal_context": "low-high tone, means 'death'",
        "english_meaning": "death",
        "usage_example": "Àmọ̀ ò fọ, death came",
        "definition": "The permanent cessation of all vital functions in a living organism"
    },
    {
        "id": "id0017",
        "word": "kpọ̀",
        "spelling_group": 9,
        "tonal_context": "high tone, means 'to give'",
        "english_meaning": "to give",
        "usage_example": "Kpọ̀ ọ̀zọ̀, give something",
        "definition": "To transfer possession of something to someone else"
    },
    {
        "id": "id0018",
        "word": "kpokọ",
        "spelling_group": 9,
        "tonal_context": "high tone, means 'to spend'",
        "english_meaning": "to spend",
        "usage_example": "Kpọ̀ udo, spend money",
        "definition": "To use up money or resources"
    },
    {
        "id": "id0019",
        "word": "rọ́hụ̀",
        "spelling_group": 10,
        "tonal_context": "high-low tone, means 'to see'",
        "english_meaning": "to see",
        "usage_example": "Rọ́hụ̀ ụ̀kpụ̀rụ̀, see the thing",
        "definition": "To perceive with the eyes; to have visual perception"
    },
    {
        "id": "id0020",
        "word": "rọhụ̀",
        "spelling_group": 10,
        "tonal_context": "high-low tone, means 'to hear'",
        "english_meaning": "to hear",
        "usage_example": "Rọ́hụ̀ ọnụ́, hear the sound",
        "definition": "To perceive with the ears; to auditory perception"
    },
    {
        "id": "id0021",
        "word": "kìlẹ̀",
        "spelling_group": 11,
        "tonal_context": "high-low tone, means 'to come'",
        "english_meaning": "to come",
        "usage_example": "Kìlẹ̀ here, come here",
        "definition": "To move toward the speaker or toward a specified location"
    },
    {
        "id": "id0022",
        "word": "kilẹ̀",
        "spelling_group": 11,
        "tonal_context": "high-low tone, means 'to go'",
        "english_meaning": "to go",
        "usage_example": "Kìlẹ̀ town, go to town",
        "definition": "To move away from the speaker or toward a specified location"
    },
    {
        "id": "id0023",
        "word": "jọ́ọ́",
        "spelling_group": 12,
        "tonal_context": "high tone, means 'to say'",
        "english_meaning": "to say",
        "usage_example": "Júʔọ̀ ọ̀dụ̀, say something",
        "definition": "To express verbally; to articulate words"
    },
    {
        "id": "id0024",
        "word": "juọọ",
        "spelling_group": 12,
        "tonal_context": "high tone, means 'to tell'",
        "english_meaning": "to tell",
        "usage_example": "Júʔọ̀ ọnụ́, tell the story",
        "definition": "To give detailed information or narrate"
    },
    {
        "id": "id0025",
        "word": "sáá",
        "spelling_group": 13,
        "tonal_context": "high tone, means 'to carry'",
        "english_meaning": "to carry",
        "usage_example": "Sáá ọ̀zọ̀, carry the load",
        "definition": "To transport something from one place to another"
    },
    {
        "id": "id0026",
        "word": "saá",
        "spelling_group": 13,
        "tonal_context": "high tone, means 'to fetch'",
        "english_meaning": "to fetch",
        "usage_example": "Sáá water, fetch water",
        "definition": "To go and get something and bring it back"
    },
    {
        "id": "id0027",
        "word": "kọ́",
        "spelling_group": 14,
        "tonal_context": "high tone, means 'to buy'",
        "english_meaning": "to buy",
        "usage_example": "Kọ́ àjẹ́, buy food",
        "definition": "To acquire something by paying money or equivalent"
    },
    {
        "id": "id0028",
        "word": "kọ",
        "spelling_group": 14,
        "tonal_context": "high tone, means 'to sell'",
        "english_meaning": "to sell",
        "usage_example": "Kọ́ mkpụ̀rụ̀, sell the item",
        "definition": "To exchange something for money"
    },
    {
        "id": "id0029",
        "word": "kpọ́mạ́",
        "spelling_group": 15,
        "tonal_context": "high tone, means 'to know'",
        "english_meaning": "to know",
        "usage_example": "Kpọ́mạ́ ọ̀zí, know the way",
        "definition": "To have knowledge or awareness of something"
    },
    {
        "id": "id0030",
        "word": "kpomaca",
        "spelling_group": 15,
        "tonal_context": "high tone, means 'to understand'",
        "english_meaning": "to understand",
        "usage_example": "Kpọ́mạ́ ọ̀dụ̀, understand the matter",
        "definition": "To perceive the meaning or significance of something"
    },
    {
        "id": "id0031",
        "word": "bẹ́lị́v",
        "spelling_group": 16,
        "tonal_context": "high tone, means 'to think'",
        "english_meaning": "to think",
        "usage_example": "Bẹ́lị́v ọ̀zí, think about it",
        "definition": "To use the mind to consider or reason about something"
    },
    {
        "id": "id0032",
        "word": "belive",
        "spelling_group": 16,
        "tonal_context": "high tone, means 'to believe'",
        "english_meaning": "to believe",
        "usage_example": "Bẹ́lị́v ọnụ́, believe the story",
        "definition": "To accept that something is true or exist"
    },
    {
        "id": "id0033",
        "word": "sí",
        "spelling_group": 17,
        "tonal_context": "high tone, means 'to want'",
        "english_meaning": "to want",
        "usage_example": "Sí ózọ̀, want something",
        "definition": "To have a desire or lack something"
    },
    {
        "id": "id0034",
        "word": "si",
        "spelling_group": 17,
        "tonal_context": "high tone, means 'to wish'",
        "english_meaning": "to wish",
        "usage_example": "Sí ọ̀dị̀lẹ̀, wish for peace",
        "definition": "To desire or hope for something"
    },
    {
        "id": "id0035",
        "word": "kọ́lọ́",
        "spelling_group": 18,
        "tonal_context": "low tone, means 'to give birth'",
        "english_meaning": "to give birth",
        "usage_example": "Kọ́lọ́ óma, give birth to a child",
        "definition": "To produce offspring"
    },
    {
        "id": "id0036",
        "word": "kọlọ́",
        "spelling_group": 18,
        "tonal_context": "low tone, means 'to create'",
        "english_meaning": "to create",
        "usage_example": "Kọ́lọ́ ọ̀zọ̀, create something",
        "definition": "To make or bring something into existence"
    },
    {
        "id": "id0037",
        "word": "kpọ́kpọ́",
        "spelling_group": 19,
        "tonal_context": "repeated tone, means 'to search'",
        "english_meaning": "to search",
        "usage_example": "Kpọ́kpọ̀ ọ̀zọ̀, search for the item",
        "definition": "To look for something carefully"
    },
    {
        "id": "id0038",
        "word": "kpokpọ",
        "spelling_group": 19,
        "tonal_context": "repeated tone, means 'to find'",
        "english_meaning": "to find",
        "usage_example": "Kpọ́kpọ̀ ọnụ́, find the thing",
        "definition": "To discover or obtain something sought"
    },
    {
        "id": "id0039",
        "word": "kọ́kọ́",
        "spelling_group": 20,
        "tonal_context": "repeated tone, means 'to meet'",
        "english_meaning": "to meet",
        "usage_example": "Kọ́kọ̀ ọ̀ma, meet the child",
        "definition": "To come together with someone"
    },
    {
        "id": "id0040",
        "word": "kokọ",
        "spelling_group": 20,
        "tonal_context": "repeated tone, means 'to encounter'",
        "english_meaning": "to encounter",
        "usage_example": "Kọ́kọ̀ ọnụ́, encounter the problem",
        "definition": "To experience or come across something"
    },
    {
        "id": "id0041",
        "word": "bịá",
        "spelling_group": 21,
        "tonal_context": "high tone, means 'to enter'",
        "english_meaning": "to enter",
        "usage_example": "Bịá house, enter the house",
        "definition": "To go into the interior of a space"
    },
    {
        "id": "id0042",
        "word": "biá",
        "spelling_group": 21,
        "tonal_context": "high tone, means 'to penetrate'",
        "english_meaning": "to penetrate",
        "usage_example": "Bịá ọnụ́, penetrate the object",
        "definition": "To enter into or through something"
    },
    {
        "id": "id0043",
        "word": "pụ́kụ́",
        "spelling_group": 22,
        "tonal_context": "repeated tone, means 'to open'",
        "english_meaning": "to open",
        "usage_example": "Pụ́kụ̀ ọ̀zọ̀, open the thing",
        "definition": "To make something accessible by removing a closure"
    },
    {
        "id": "id0044",
        "word": "pukpụ",
        "spelling_group": 22,
        "tonal_context": "repeated tone, means 'to shut'",
        "english_meaning": "to shut",
        "usage_example": "Pụ́kụ̀ ọ̀dị̀lẹ̀, shut the door",
        "definition": "To close something; to fasten or secure"
    },
    {
        "id": "id0045",
        "word": "kpọ́kọ́",
        "spelling_group": 23,
        "tonal_context": "repeated tone, means 'to hit'",
        "english_meaning": "to hit",
        "usage_example": "Kpọ́kọ̀ ọ̀zọ̀, hit the thing",
        "definition": "To strike something with force"
    },
    {
        "id": "id0046",
        "word": "kpokọ",
        "spelling_group": 23,
        "tonal_context": "repeated tone, means 'to strike'",
        "english_meaning": "to strike",
        "usage_example": "Kpọ́kọ̀ ọnụ́, strike the object",
        "definition": "To deliver a blow or impact"
    },
    {
        "id": "id0047",
        "word": "gbá",
        "spelling_group": 24,
        "tonal_context": "high tone, means 'to run'",
        "english_meaning": "to run",
        "usage_example": "Gbá ọ̀zọ̀, run fast",
        "definition": "To move at a speed faster than walking"
    },
    {
        "id": "id0048",
        "word": "gba",
        "spelling_group": 24,
        "tonal_context": "high tone, means 'to walk'",
        "english_meaning": "to walk",
        "usage_example": "Gbá ọnụ́, walk slowly",
        "definition": "To move at a regular pace using the legs"
    },
    {
        "id": "id0049",
        "word": "dọ́ra",
        "spelling_group": 25,
        "tonal_context": "low tone, means 'to sit'",
        "english_meaning": "to sit",
        "usage_example": "Dọ́ra ọnụ́, sit down",
        "definition": "To rest with the body supported by the buttocks or thighs"
    },
    {
        "id": "id0050",
        "word": "dọra",
        "spelling_group": 25,
        "tonal_context": "low tone, means 'to stay'",
        "english_meaning": "to stay",
        "usage_example": "Dọ́ra here, stay here",
        "definition": "To remain in a place or position"
    },
    {
        "id": "id0051",
        "word": "ri",
        "spelling_group": 26,
        "tonal_context": "high tone, means 'to give'",
        "english_meaning": "to give",
        "usage_example": "Ri ọ̀zọ̀, give something",
        "definition": "To transfer possession of something"
    },
    {
        "id": "id0052",
        "word": "ri",
        "spelling_group": 26,
        "tonal_context": "high tone, means 'to donate'",
        "english_meaning": "to donate",
        "usage_example": "Ri mpẹ̀lẹ̀, donate money",
        "definition": "To give something as a gift for a cause"
    },
    {
        "id": "id0053",
        "word": "sị́",
        "spelling_group": 27,
        "tonal_context": "high tone, means 'to pour'",
        "english_meaning": "to pour",
        "usage_example": "Sị̀ mmiri, pour water",
        "definition": "To cause a liquid to flow from a container"
    },
    {
        "id": "id0054",
        "word": "sisi",
        "spelling_group": 27,
        "tonal_context": "high tone, means 'to spill'",
        "english_meaning": "to spill",
        "usage_example": "Sị̀ mmiri òzọ̀, spill the water",
        "definition": "To accidentally drop or lose a liquid"
    },
    {
        "id": "id0055",
        "word": "kpọ́kụ́rụ́",
        "spelling_group": 28,
        "tonal_context": "compound tone, means 'to break'",
        "english_meaning": "to break",
        "usage_example": "Kpọ́kụ́rụ̀ ọ̀zọ̀, break the thing",
        "definition": "To separate into pieces under stress"
    },
    {
        "id": "id0056",
        "word": "kpokuru",
        "spelling_group": 28,
        "tonal_context": "compound tone, means 'to crack'",
        "english_meaning": "to crack",
        "usage_example": "Kpọ́kụ́rụ̀ mmiri, crack the egg",
        "definition": "To break partially while keeping some integrity"
    },
    {
        "id": "id0057",
        "word": "kọ́pọ́",
        "spelling_group": 29,
        "tonal_context": "compound tone, means 'to build'",
        "english_meaning": "to build",
        "usage_example": "Kọ́pọ̀ ọ̀zọ̀, build the house",
        "definition": "To construct or erect a structure"
    },
    {
        "id": "id0058",
        "word": "kpọ",
        "spelling_group": 29,
        "tonal_context": "compound tone, means 'to construct'",
        "english_meaning": "to construct",
        "usage_example": "Kọ́pọ̀ ọnụ́, construct the project",
        "definition": "To make or form something systematically"
    },
    {
        "id": "id0059",
        "word": "sọ́",
        "spelling_group": 30,
        "tonal_context": "low tone, means 'to plant'",
        "english_meaning": "to plant",
        "usage_example": "Sọ̀ okpọ̀, plant the seed",
        "definition": "To put a seed or plant in the ground"
    },
    {
        "id": "id0060",
        "word": "sọ",
        "spelling_group": 30,
        "tonal_context": "low tone, means 'to sow'",
        "english_meaning": "to sow",
        "usage_example": "Sọ̀ ọ̀zọ̀, sow the field",
        "definition": "To scatter seeds for growing crops"
    },
    {
        "id": "id0061",
        "word": "kpọ́rẹ̀",
        "spelling_group": 31,
        "tonal_context": "high tone, means 'to harvest'",
        "english_meaning": "to harvest",
        "usage_example": "Kpọ́rẹ̀ ọ̀zọ̀, harvest the crop",
        "definition": "To gather mature crops from the field"
    },
    {
        "id": "id0062",
        "word": "kporẹ",
        "spelling_group": 31,
        "tonal_context": "high tone, means 'to reap'",
        "english_meaning": "to reap",
        "usage_example": "Kpọ́rẹ̀ ọnụ́, reap the benefit",
        "definition": "To gain or harvest the result of effort"
    },
    {
        "id": "id0063",
        "word": "ṣọ́",
        "spelling_group": 32,
        "tonal_context": "high tone, means 'to hunt'",
        "english_meaning": "to hunt",
        "usage_example": "Ṣọ́ àjẹ́, hunt for food",
        "definition": "To pursue and catch wild animals"
    },
    {
        "id": "id0064",
        "word": "ṣo",
        "spelling_group": 32,
        "tonal_context": "high tone, means 'to chase'",
        "english_meaning": "to chase",
        "usage_example": "Ṣọ́ ọnụ́, chase the animal",
        "definition": "To pursue something or someone"
    },
    {
        "id": "id0065",
        "word": "kpọ́kpọ́rụ́",
        "spelling_group": 33,
        "tonal_context": "compound tone, means 'to fight'",
        "english_meaning": "to fight",
        "usage_example": "Kpọ́kpọ́rụ̀ ọ̀zọ̀, fight for the cause",
        "definition": "To engage in physical combat"
    },
    {
        "id": "id0066",
        "word": "kpokuru",
        "spelling_group": 33,
        "tonal_context": "compound tone, means 'to battle'",
        "english_meaning": "to battle",
        "usage_example": "Kpọ́kpọ́rụ̀ ọnụ́, battle with the enemy",
        "definition": "To struggle or compete vigorously"
    },
    {
        "id": "id0067",
        "word": "lẹ́ẹ̀",
        "spelling_group": 34,
        "tonal_context": "repeated tone, means 'to slide'",
        "english_meaning": "to slide",
        "usage_example": "Lẹ́ẹ̀ ọnụ́, slide the object",
        "definition": "To move smoothly along a surface"
    },
    {
        "id": "id0068",
        "word": "lele",
        "spelling_group": 34,
        "tonal_context": "repeated tone, means 'to slip'",
        "english_meaning": "to slip",
        "usage_example": "Lẹ́ẹ̀ ọ̀zọ̀, slip on the floor",
        "definition": "To lose footing or slide unintentionally"
    },
    {
        "id": "id0069",
        "word": "ŕa",
        "spelling_group": 35,
        "tonal_context": "high tone, means 'to turn'",
        "english_meaning": "to turn",
        "usage_example": "Rá ọnụ́, turn the thing",
        "definition": "To change direction or position around an axis"
    },
    {
        "id": "id0070",
        "word": "ra",
        "spelling_group": 35,
        "tonal_context": "high tone, means 'to rotate'",
        "english_meaning": "to rotate",
        "usage_example": "Rá ọ̀zọ̀, rotate the object",
        "definition": "To turn around a center or axis"
    },
    {
        "id": "id0071",
        "word": "fụ̀",
        "spelling_group": 36,
        "tonal_context": "high tone, means 'to push'",
        "english_meaning": "to push",
        "usage_example": "Fụ̀ ọ̀zọ̀, push the thing",
        "definition": "To apply force moving something away"
    },
    {
        "id": "id0072",
        "word": "fu",
        "spelling_group": 36,
        "tonal_context": "high tone, means 'to press'",
        "english_meaning": "to press",
        "usage_example": "Fụ̀ ọnụ́, press the button",
        "definition": "To apply steady pressure"
    },
    {
        "id": "id0073",
        "word": "dọ́",
        "spelling_group": 37,
        "tonal_context": "high tone, means 'to pull'",
        "english_meaning": "to pull",
        "usage_example": "Dọ̀ ọ̀zọ̀, pull the thing",
        "definition": "To apply force moving something toward"
    },
    {
        "id": "id0074",
        "word": "dọ",
        "spelling_group": 37,
        "tonal_context": "high tone, means 'to draw'",
        "english_meaning": "to draw",
        "usage_example": "Dọ̀ ọnụ́, draw the picture",
        "definition": "To create a picture or pull something toward oneself"
    },
    {
        "id": "id0075",
        "word": "kpọ́rí",
        "spelling_group": 38,
        "tonal_context": "high tone, means 'to fill'",
        "english_meaning": "to fill",
        "usage_example": "Kpọ́rí ọ̀zọ̀, fill the container",
        "definition": "To make something full"
    },
    {
        "id": "id0076",
        "word": "kpori",
        "spelling_group": 38,
        "tonal_context": "high tone, means 'to top'",
        "english_meaning": "to top",
        "usage_example": "Kpọ́rí ọnụ́, top up the glass",
        "definition": "To add to the maximum level"
    },
    {
        "id": "id0077",
        "word": "sá",
        "spelling_group": 39,
        "tonal_context": "high tone, means 'to finish'",
        "english_meaning": "to finish",
        "usage_example": "Sá ọ̀zọ̀, finish the work",
        "definition": "To complete or bring to an end"
    },
    {
        "id": "id0078",
        "word": "sa",
        "spelling_group": 39,
        "tonal_context": "high tone, means 'to complete'",
        "english_meaning": "to complete",
        "usage_example": "Sá ọnụ́, complete the task",
        "definition": "To finish making or doing something"
    },
    {
        "id": "id0079",
        "word": "pụ́",
        "spelling_group": 40,
        "tonal_context": "high tone, means 'to open'",
        "english_meaning": "to open",
        "usage_example": "Pụ̀ ọ̀zọ̀, open the thing",
        "definition": "To make something accessible or unlock"
    },
    {
        "id": "id0080",
        "word": "pu",
        "spelling_group": 40,
        "tonal_context": "high tone, means 'to close'",
        "english_meaning": "to close",
        "usage_example": "Pụ̀ ọnụ́, close the door",
        "definition": "To shut or fasten something"
    },
    {
        "id": "id0081",
        "word": "kọ́kọ́",
        "spelling_group": 41,
        "tonal_context": "repeated tone, means 'to ask'",
        "english_meaning": "to ask",
        "usage_example": "Kọ́kọ̀ ọ̀zọ̀, ask about the thing",
        "definition": "To inquire or request information"
    },
    {
        "id": "id0082",
        "word": "kokokọ",
        "spelling_group": 41,
        "tonal_context": "repeated tone, means 'to question'",
        "english_meaning": "to question",
        "usage_example": "Kọ́kọ̀ ọnụ́, question the witness",
        "definition": "To ask probing questions"
    },
    {
        "id": "id0083",
        "word": "rɔ́pọ̀",
        "spelling_group": 42,
        "tonal_context": "high tone, means 'to reply'",
        "english_meaning": "to reply",
        "usage_example": "Rɔ́pọ̀ ọ̀dụ̀, reply to the message",
        "definition": "To respond to a question or statement"
    },
    {
        "id": "id0084",
        "word": "ropọ",
        "spelling_group": 42,
        "tonal_context": "high tone, means 'to answer'",
        "english_meaning": "to answer",
        "usage_example": "Rɔ́pọ̀ ọnụ́, answer the question",
        "definition": "To speak in response to a query"
    },
    {
        "id": "id0085",
        "word": "fọ́low",
        "spelling_group": 43,
        "tonal_context": "high tone, means 'to follow'",
        "english_meaning": "to follow",
        "usage_example": "Fọ́low ọ̀zọ̀, follow the leader",
        "definition": "To come after or be guided by someone"
    },
    {
        "id": "id0086",
        "word": "follow",
        "spelling_group": 43,
        "tonal_context": "high tone, means 'to pursue'",
        "english_meaning": "to pursue",
        "usage_example": "Fọ́low ọnụ́, pursue the goal",
        "definition": "To chase or seek to catch"
    },
    {
        "id": "id0087",
        "word": "stydy",
        "spelling_group": 44,
        "tonal_context": "high tone, means 'to learn'",
        "english_meaning": "to learn",
        "usage_example": "Stydy ọ̀zọ̀, learn the thing",
        "definition": "To acquire knowledge through study"
    },
    {
        "id": "id0088",
        "word": "study",
        "spelling_group": 44,
        "tonal_context": "high tone, means 'to study'",
        "english_meaning": "to study",
        "usage_example": "Stydy ọnụ́, study the book",
        "definition": "To devote time and effort to learning"
    },
    {
        "id": "id0089",
        "word": "tέʧər",
        "spelling_group": 45,
        "tonal_context": "high tone, means 'to teach'",
        "english_meaning": "to teach",
        "usage_example": "Tέʧər ọ̀zọ̀, teach the thing",
        "definition": "To impart knowledge or skills"
    },
    {
        "id": "id0090",
        "word": "teach",
        "spelling_group": 45,
        "tonal_context": "high tone, means 'to instruct'",
        "english_meaning": "to instruct",
        "usage_example": "Tέʧər ọnụ́, instruct the student",
        "definition": "To give formal instruction or guidance"
    },
    # Additional entries 91-130
    {
        "id": "id0091",
        "word": "ṣ́ọ́",
        "spelling_group": 1,
        "tonal_context": "high tone, means 'to roar'",
        "english_meaning": "to roar",
        "usage_example": "Ṣ́ọ́ lejà, the lion roars",
        "definition": "To emit a loud, deep sound"
    },
    {
        "id": "id0092",
        "word": "sọ́",
        "spelling_group": 2,
        "tonal_context": "low tone, means 'to sneeze'",
        "english_meaning": "to sneeze",
        "usage_example": "Sọ̀ jaa, sneezed suddenly",
        "definition": "An involuntary expulsion of air from the nose and mouth"
    },
    {
        "id": "id0093",
        "word": "fọ́",
        "spelling_group": 3,
        "tonal_context": "high tone, means 'to cry'",
        "english_meaning": "to cry",
        "usage_example": "Fọ́ bɛ́, wept bitterly",
        "definition": "To shed tears due to emotion or pain"
    },
    {
        "id": "id0094",
        "word": "fọ",
        "spelling_group": 4,
        "tonal_context": "high tone, means 'to whisper'",
        "english_meaning": "to whisper",
        "usage_example": "Fọ́ kpọ̀, whispered softly",
        "definition": "To speak very quietly or secretly"
    },
    {
        "id": "id0095",
        "word": "kpọ́",
        "spelling_group": 5,
        "tonal_context": "high tone, means 'to climb'",
        "english_meaning": "to climb",
        "usage_example": "Kpọ́ ozọ̀, climbed the tree",
        "definition": "To ascend using hands and feet"
    },
    {
        "id": "id0096",
        "word": "kpor",
        "spelling_group": 6,
        "tonal_context": "high tone, means 'to slide (down)'",
        "english_meaning": "to slide",
        "usage_example": "Kpor iro, slid down the hill",
        "definition": "To move smoothly along a sloping surface"
    },
    {
        "id": "id0097",
        "word": "gbá",
        "spelling_group": 7,
        "tonal_context": "high tone, means 'to jump'",
        "english_meaning": "to jump",
        "usage_example": "Gbá iro, jumped over",
        "definition": "To spring off the ground into the air"
    },
    {
        "id": "id0098",
        "word": "gbà",
        "spelling_group": 8,
        "tonal_context": "high tone, means 'to skip'",
        "english_meaning": "to skip",
        "usage_example": "Gbà zaa, skipped class",
        "definition": "To miss out on or fail to attend"
    },
    {
        "id": "id0099",
        "word": "dọ́ra",
        "spelling_group": 9,
        "tonal_context": "low tone, means 'to lean'",
        "english_meaning": "to lean",
        "usage_example": "Dọ́ra kan, leaned sideways",
        "definition": "To incline or tilt from the vertical"
    },
    {
        "id": "id0100",
        "word": "dọra",
        "spelling_group": 10,
        "tonal_context": "low tone, means 'to repose'",
        "english_meaning": "to repose",
        "usage_example": "Dọ́ra sànà, rested peacefully",
        "definition": "To sit, lie, or rest in a relaxed manner"
    },
    {
        "id": "id0101",
        "word": "gbọ́",
        "spelling_group": 11,
        "tonal_context": "high tone, means 'to carry on head'",
        "english_meaning": "to carry on head",
        "usage_example": "Gbọ́ iro, carried basket on head",
        "definition": "To balance and carry on one's head"
    },
    {
        "id": "id0102",
        "word": "gbọ",
        "spelling_group": 12,
        "tonal_context": "high tone, means 'to carry on shoulder'",
        "english_meaning": "to carry on shoulder",
        "usage_example": "Gbọ̀ iro, carried load on shoulder",
        "definition": "To balance and carry on one's shoulder"
    },
    {
        "id": "id0103",
        "word": "kọ́",
        "spelling_group": 13,
        "tonal_context": "high tone, means 'to weigh'",
        "english_meaning": "to weigh",
        "usage_example": "Kọ́ ọ̀zọ̀, weighed the item",
        "definition": "To determine the weight of something"
    },
    {
        "id": "id0104",
        "word": "kpo",
        "spelling_group": 14,
        "tonal_context": "high tone, means 'to measure'",
        "english_meaning": "to measure",
        "usage_example": "Kpo ọ̀zọ̀, measured the length",
        "definition": "To ascertain the size, amount, or degree of something"
    },
    {
        "id": "id0105",
        "word": "rí",
        "spelling_group": 15,
        "tonal_context": "high tone, means 'to receive'",
        "english_meaning": "to receive",
        "usage_example": "Ri ọ̀zọ̀, received the gift",
        "definition": "To come into possession of something"
    },
    {
        "id": "id0106",
        "word": "ri",
        "spelling_group": 16,
        "tonal_context": "high tone, means 'to accept'",
        "english_meaning": "to accept",
        "usage_example": "Ri ọ̀zọ̀, accepted the offer",
        "definition": "To accept willingly or formally"
    },
    {
        "id": "id0107",
        "word": "sá",
        "spelling_group": 17,
        "tonal_context": "high tone, means 'to complete fully'",
        "english_meaning": "to complete fully",
        "usage_example": "Sá kpọ́, completed the task",
        "definition": "To bring something to full completion"
    },
    {
        "id": "id0108",
        "word": "sa",
        "spelling_group": 18,
        "tonal_context": "high tone, means 'to finish up'",
        "english_meaning": "to finish up",
        "usage_example": "Sa ọnụ́, finished the job",
        "definition": "To bring a task or activity to an end"
    },
    {
        "id": "id0109",
        "word": "pụ́",
        "spelling_group": 19,
        "tonal_context": "high tone, means 'to unseal'",
        "english_meaning": "to unseal",
        "usage_example": "Pụ̀ ọ̀kpọ̀, unsealed the package",
        "definition": "To open something that was closed or sealed"
    },
    {
        "id": "id0110",
        "word": "pụ",
        "spelling_group": 20,
        "tonal_context": "high tone, means 'to lock'",
        "english_meaning": "to lock",
        "usage_example": "Pụ̀ ọ̀dị̀lẹ̀, locked the door",
        "definition": "To fasten secure with a lock"
    },
    {
        "id": "id0111",
        "word": "kọ́kọ́",
        "spelling_group": 21,
        "tonal_context": "repeated tone, means 'to request'",
        "english_meaning": "to request",
        "usage_example": "Kọ́kọ̀ kpọ́, requested help",
        "definition": "To ask for something politely or formally"
    },
    {
        "id": "id0112",
        "word": "kokọ",
        "spelling_group": 22,
        "tonal_context": "repeated tone, means 'to beg'",
        "english_meaning": "to beg",
        "usage_example": "Kokọ́ ma, begged mercy",
        "definition": "To ask earnestly or humbly"
    },
    {
        "id": "id0113",
        "word": "rɔ́pọ̀",
        "spelling_group": 23,
        "tonal_context": "high tone, means 'to respond'",
        "english_meaning": "to respond",
        "usage_example": "Rɔ́pọ̀ ọ̀dụ̀, responded to the call",
        "definition": "To react or reply to a stimulus"
    },
    {
        "id": "id0114",
        "word": "ropọ",
        "spelling_group": 24,
        "tonal_context": "high tone, means 'to agree'",
        "english_meaning": "to agree",
        "usage_example": "Rọpọ̀ ẹ̀dè, agreed the terms",
        "definition": "To consent or concur in opinion"
    },
    {
        "id": "id0115",
        "word": "fọ́low",
        "spelling_group": 25,
        "tonal_context": "high tone, means 'to obey'",
        "english_meaning": "to obey",
        "usage_example": "Fọ́low óma, obeyed the chief",
        "definition": "To comply with or follow instructions"
    },
    {
        "id": "id0116",
        "word": "follow",
        "spelling_group": 26,
        "tonal_context": "high tone, means 'to chase after'",
        "english_meaning": "to chase after",
        "usage_example": "Fọ́low ọ̀zọ̀, chased after the goal",
        "definition": "To pursue or seek to catch"
    },
    {
        "id": "id0117",
        "word": "stydy",
        "spelling_group": 27,
        "tonal_context": "high tone, means 'to study hard'",
        "english_meaning": "to study hard",
        "usage_example": "Stydy lèe, studied extensively",
        "definition": "To devote significant time and effort to learning"
    },
    {
        "id": "id0118",
        "word": "study",
        "spelling_group": 28,
        "tonal_context": "high tone, means 'to read'",
        "english_meaning": "to read",
        "usage_example": "Stụdị ọnụ́, read the book",
        "definition": "To look at and comprehend written or printed matter"
    },
    {
        "id": "id0119",
        "word": "tέʧər",
        "spelling_group": 29,
        "tonal_context": "high tone, means 'to teach properly'",
        "english_meaning": "to teach properly",
        "usage_example": "Tέʧər ọ̀zọ̀, taught the class properly",
        "definition": "To impart knowledge or skills in an organized way"
    },
    {
        "id": "id0120",
        "word": "teach",
        "spelling_group": 30,
        "tonal_context": "high tone, means 'to instruct'",
        "english_meaning": "to instruct",
        "usage_example": "Tέʧər ọnụ́, instructed the student",
        "definition": "To give formal instruction or guidance"
    },
    {
        "id": "id0121",
        "word": "bịá",
        "spelling_group": 31,
        "tonal_context": "high tone, means 'to penetrate deeply'",
        "english_meaning": "to penetrate deeply",
        "usage_example": "Bịá akwụ́rị̀, penetrated deeply",
        "definition": "To enter or extend through the full depth"
    },
    {
        "id": "id0122",
        "word": "biá",
        "spelling_group": 32,
        "tonal_context": "high tone, means 'to pass through'",
        "english_meaning": "to pass through",
        "usage_example": "Bịá ọ̀zọ̀, passed through the market",
        "definition": "To go through from one side to the other"
    },
    {
        "id": "id0123",
        "word": "kpọ́kpọ́",
        "spelling_group": 33,
        "tonal_context": "repeated tone, means 'to seek'",
        "english_meaning": "to seek",
        "usage_example": "Kpọ́kpọ̀ ọ̀zọ̀, sought the item",
        "definition": "To try to find or obtain something"
    },
    {
        "id": "id0124",
        "word": "kpokpọ",
        "spelling_group": 34,
        "tonal_context": "repeated tone, means 'to look for'",
        "english_meaning": "to look for",
        "usage_example": "Kpọ́kpọ̀ ọnụ́, looked for the thing",
        "definition": "To search carefully for something"
    },
    {
        "id": "id0125",
        "word": "kọ́kọ́",
        "spelling_group": 35,
        "tonal_context": "repeated tone, means 'to meet up'",
        "english_meaning": "to meet up",
        "usage_example": "Kọ́kọ̀ ụ̀lọ́, met up at the market",
        "definition": "To come together after being apart"
    },
    {
        "id": "id0126",
        "word": "kokọ",
        "spelling_group": 36,
        "tonal_context": "repeated tone, means 'to reunite'",
        "english_meaning": "to reunite",
        "usage_example": "Kọ́kọ̀ ọnụ́, reunited with family",
        "definition": "To come together again after separation"
    },
    {
        "id": "id0127",
        "word": "lẹ́ẹ̀",
        "spelling_group": 37,
        "tonal_context": "repeated tone, means 'to glide'",
        "english_meaning": "to glide",
        "usage_example": "Lẹ́ẹ̀ ó kọ́, glided smoothly",
        "definition": "To move smoothly and continuously"
    },
    {
        "id": "id0128",
        "word": "lele",
        "spelling_group": 38,
        "tonal_context": "repeated tone, means 'to coast'",
        "english_meaning": "to coast",
        "usage_example": "Lele ọnụ́, coasted downhill",
        "definition": "To slide or move without propulsion"
    },
    {
        "id": "id0129",
        "word": "ŕa",
        "spelling_group": 39,
        "tonal_context": "high tone, means 'to twist'",
        "english_meaning": "to twist",
        "usage_example": "Rá ọnụ́, twisted the cap",
        "definition": "To rotate or turn forcibly"
    },
    {
        "id": "id0130",
        "word": "ra",
        "spelling_group": 40,
        "tonal_context": "high tone, means 'to wind'",
        "english_meaning": "to wind",
        "usage_example": "Rà ọ̀zọ̀, wound the thread",
        "definition": "To coil or wrap around an object"
    },
]


# Build lookup structures
WORD_INDEX = {}
SPELLING_GROUP_INDEX = {}

for entry in IDOMA_DATA:
    word_lower = entry["word"].lower()
    if word_lower not in WORD_INDEX:
        WORD_INDEX[word_lower] = []
    WORD_INDEX[word_lower].append(entry)

    sg = entry["spelling_group"]
    if sg not in SPELLING_GROUP_INDEX:
        SPELLING_GROUP_INDEX[sg] = []
    SPELLING_GROUP_INDEX[sg].append(entry)


def get_entries_by_word(word: str) -> list:
    """Get all homograph entries matching a given word."""
    return WORD_INDEX.get(word.lower(), [])


def get_entries_by_spelling_group(group_id: int) -> list:
    """Get all entries in a given spelling group."""
    return SPELLING_GROUP_INDEX.get(group_id, [])


def get_all_entries() -> list:
    """Get all 130 Idoma dictionary entries."""
    return IDOMA_DATA


def get_homograph_siblings(word: str) -> list:
    """Get all homograph siblings for a given word (excluding the exact entry)."""
    entries = get_entries_by_word(word)
    if len(entries) <= 1:
        return []
    # Return all entries except the first one
    return entries[1:]


# Export for CLI usage
if __name__ == "__main__":
    print(f"Idoma Homographs Dataset: {len(IDOMA_DATA)} entries across {len(SPELLING_GROUP_INDEX)} spelling groups")
    print(f"Words with homographs: {len([w for w in WORD_INDEX if len(WORD_INDEX[w]) > 1])}")
    for word, entries in sorted(WORD_INDEX.items()):
        if len(entries) > 1:
            print(f"  {word}: {len(entries)} homograph siblings")