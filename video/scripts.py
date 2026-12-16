"""Scripts of the 4 session videos -> spec.json (run: python3 scripts.py)."""
import json, os

RED, AMBER, GREEN = '#D03B3B', '#B26A00', '#0F8A3C'
S = ['#2A78D6', '#EB6834', '#1BAF7A', '#EDA100', '#E87BA4']

def title(t, sub, n): return {'type': 'title', 'title': t, 'subtitle': sub, 'narration': n}
def statement(t, sub, n): return {'type': 'statement', 'title': t, 'subtitle': sub, 'narration': n}
def cards(t, items, n, sub=None, **kw): return dict({'type': 'cards', 'title': t, 'subtitle': sub, 'items': items, 'narration': n}, **kw)
def steps(t, items, n, sub=None, **kw): return dict({'type': 'steps', 'title': t, 'subtitle': sub, 'items': items, 'narration': n}, **kw)
def grid(t, cells, n, cols=None, rows=None, sub=None): return {'type': 'grid', 'title': t, 'subtitle': sub, 'cells': cells, 'cols': cols, 'rows': rows, 'narration': n}
def formula(t, f, notes, n, sub=None, fsize=84): return {'type': 'formula', 'title': t, 'subtitle': sub, 'formula': f, 'notes': notes, 'narration': n, 'fsize': fsize}
def chart(t, spec, n, sub=None): return {'type': 'chart', 'title': t, 'subtitle': sub, 'chart': spec, 'narration': n}
def c(title_, text='', **kw): return dict({'title': title_, 'text': text}, **kw)

# ---------------------------------------------------------------- Session 1
s1 = [
    title('Introduction to marketing strategy', 'Session 1 · Strategy, goals and SWOT',
          "Welcome to session one of Marketing Strategy. In this video, you will see what marketing strategy is, how to define your business, how to set SMART goals, and how to run a SWOT analysis."),
    chart('How the course is graded', {'kind': 'seg', 'suf': '%', 'items': [
        {'label': 'Exam', 'value': 30}, {'label': 'Markstrat firm performance', 'value': 25},
        {'label': 'Final presentation', 'value': 25}, {'label': 'Participation', 'value': 10}, {'label': 'MCQs', 'value': 10}]},
        "First, a quick look at how you are evaluated. The final exam counts for thirty percent. Your Markstrat firm performance counts for twenty-five percent. The final presentation also counts for twenty-five percent. Participation counts for ten percent. And the two MCQs, in sessions three and four, count for the last ten percent."),
    formula('Your score in Circular Markstrat', 'SPI = (FPI + Eco-score) ÷ 2', [
        {'text': 'FPI: market shares, contribution, EBT', 'at': 2},
        {'text': 'Eco-score: brand attributes + circular initiatives', 'at': 3},
        {'text': 'Start in P0: FPI 1000 · eco-score 200 · SPI 600', 'at': 4}],
        "During the course, you run a firm in the Circular Markstrat simulation. Your yearly performance is the Share Price Index, or SPI, the average of two scores. The Financial Performance Index reflects your market shares, your contribution and your earnings before taxes. The eco-score reflects the circularity of your brands and your circular initiatives. Every firm starts in period zero with an FPI of one thousand, an eco-score of two hundred, and so an SPI of six hundred.",
        sub='Share Price Index = average of financial and circular performance'),
    cards('Corporate strategy vs marketing strategy', [
        c('Corporate strategy', 'Mission, objectives, portfolio of SBUs, resource allocation. It guides, coordinates and controls.', tag='Whole organisation'),
        c('Marketing strategy', 'Markets and segments, positioning, sustainable competitive advantage. It informs and realises.', tag='Each SBU', hl=True)],
        "Let's start with a key distinction. Corporate strategy sets the mission, the objectives, the portfolio of business units, and how resources are allocated; it guides, coordinates and controls. Marketing strategy chooses markets and segments, positions the offer and builds a sustainable competitive advantage, at the level of each strategic business unit, or SBU; it informs and realises the corporate strategy.",
        cardh=420),
    steps('Four levels of decision', ['Corporate level: top management', 'Strategic business units (markets)', 'Products and brands', 'Marketing mix: the 4P'],
          "Strategy works at four levels. At the top, management decides the corporate strategy. Below, each strategic business unit, or market, gets its own marketing strategy. Then come the products and brands. And finally the marketing instruments, the four Ps: product, price, place and promotion."),
    statement('Strategic marketing: serve selected segments better than competitors', 'Lambin · a systematic and continuous analysis of customer needs',
              "Lambin defines strategic marketing as a systematic and continuous analysis of the needs of key customer groups. The goal is to design an offering that serves selected segments more effectively than competitors. In other words: segmentation, targeting and positioning, at SBU level."),
    steps('The strategic marketing process', [
        {'title': 'Business definition and goals', 'tag': 'S1'}, {'title': 'Situation analysis and opportunities', 'tag': 'S1'},
        {'title': 'Portfolio analysis: BCG', 'tag': 'S2'}, {'title': 'Product-market strategies: Ansoff', 'tag': 'S2'},
        {'title': 'Segmentation, targeting, positioning', 'tag': 'S2 – S4'}, {'title': 'Marketing plan', 'tag': 'S2'}],
          "The whole course follows one process in six steps. Step one: define the business and the marketing goals. Step two: analyse the situation and identify growth opportunities. Step three: analyse the portfolio with the BCG matrix. Step four: choose product-market strategies with the Ansoff matrix. Step five: segmentation, targeting and positioning. Step six: write the marketing plan. This session covers steps one and two.",
          sub='The common thread of the course'),
    cards('What business are we in?', [
        c('Sheaffer', 'A direct competitor', tag='Same use, same price', at=2),
        c('Bic', 'A cheaper alternative', tag='Same use, cheaper', at=3),
        c('Luxury lighters', 'Dupont, Zippo: a gift', tag='Same purchase occasion', at=4, hl=True)],
          "Step one starts with a simple question: what business are we in? Take Parker pens. Sheaffer is a competitor, with the same use and the same price. Bic is a competitor too, with the same use but a lower price. And luxury lighters compete as well, because they share the same purchase occasion: a gift.",
          sub='Who competes with Parker pens?', cardh=360),
    statement('A customer-satisfying endeavor, not a product-producing enterprise', "Define the business from the customer's point of view",
              "So define your business from the customer's point of view. The firm is a customer-satisfying endeavor, not a product-producing enterprise. L'Oréal, for instance, says its single business is beauty, not cosmetics."),
    cards('From mission to goals', [
        c('Production goals', 'Capacity use, product and service quality'),
        c('Financial goals', 'Return on investment, profit, cash flow, shareholder value'),
        c('Marketing goals', 'Market share, volume, satisfaction, loyalty, complaints, emissions', hl=True)],
          "Next, the mission becomes goals: tangible results within a time frame. Production goals cover capacity use and quality. Financial goals cover return on investment, profit and cash flow. Marketing goals cover market share, sales volume, customer satisfaction, loyalty and even emissions.",
          cardh=400),
    cards('Every goal must be SMART', [
        c('Specific', 'Says exactly what you want', num='S'), c('Measurable', 'Has an indicator', num='M'),
        c('Attainable', 'And assignable to someone', num='A'), c('Realistic', 'Given your resources', num='R'),
        c('Time-bound', 'Has a deadline', num='T')],
          "Every goal must be SMART. Specific: it says exactly what you want. Measurable: it has an indicator. Attainable, and assignable to someone. Realistic, given your resources. And time-bound: it has a deadline.",
          cardh=400, big=True),
    cards('Is it SMART?', [
        c('Become a leader in the premium segment', 'No indicator, no deadline, vague', tag='Bad', tagcolor=RED),
        c('Increase online sales by 15%', 'Measurable, but no deadline', tag='Partly', tagcolor=AMBER),
        c('Cut response time from 24 h to 8 h within the next quarter', 'Specific, measurable, time-bound', tag='Good', tagcolor=GREEN, hl=True)],
          "Let's test three goals from the course. Become a leader in the premium segment: bad, there is no indicator and no deadline. Increase online sales by fifteen percent: only partly good, because there is no deadline. Reduce customer service response time from twenty-four to eight hours within the next quarter: that one is SMART.",
          cardh=500),
    cards('Where do opportunities come from?', [
        c('Unmet or changing needs', 'For example sensitive skin in cosmetics'),
        c('Dissatisfied buyers', 'Groups poorly served today'),
        c('New technologies', 'New ways to deliver value')],
          "Step two: find growth opportunities. They come from unmet or changing customer needs, like sensitive skin in cosmetics. From groups of dissatisfied buyers. And from new technologies that deliver value in a new way. In Markstrat, you judge a market's attractiveness by its size, its growth and the rivalry between competitors.",
          sub='In Markstrat: judge attractiveness by size, growth and rivalry', cardh=360),
    grid('The SWOT analysis', [
        c('Strengths', 'What we do well', color=S[2]), c('Weaknesses', 'What holds us back', color='#D03B3B'),
        c('Opportunities', 'Trends we can use', color=S[0]), c('Threats', 'Risks around us', color=S[1])],
         "The classic tool here is the SWOT analysis. Strengths are internal and helpful. Weaknesses are internal and harmful. Opportunities come from the external environment. Threats are external too. The goal is to find the fit between your strengths and the opportunities.",
         cols=['Helpful', 'Harmful'], rows=['Internal', 'External']),
    steps('After the SWOT: four questions', ['Which strengths are distinctive competencies?', 'Do they match the key success factors?',
                                              'Which weaknesses disqualify us?', 'Does a strategy emerge?'],
          "After the SWOT, ask four questions. Which strengths are real distinctive competencies? Do they match the key success factors of the market? Which weaknesses disqualify you from some opportunities? And finally, does a clear strategy emerge?"),
    statement('Define the business, set SMART goals, find the fit', 'Next: the BCG matrix and the Ansoff matrix',
              "To sum up: define your business from the customer's side, turn it into SMART goals, and use the SWOT to find the fit between strengths and opportunities. In session two, we analyse the portfolio with the BCG matrix."),
]

# ---------------------------------------------------------------- Session 2
s2 = [
    title('Portfolio, Ansoff and STP', 'Session 2 · Steps 3 to 6 of the process',
          "Welcome to session two. We cover steps three to six of the strategic marketing process: portfolio analysis with the BCG matrix, growth strategies with the Ansoff matrix, segmentation, targeting and positioning, and the marketing plan. We finish with the basics of the circular economy."),
    cards('Portfolio analysis: at which level?', [
        c('Corporate level', 'Compare business units and allocate money across SBUs', tag='Across SBUs'),
        c('SBU level', 'Compare brands within one business unit. This is what you do in Markstrat.', tag='Across brands', hl=True)],
          "Portfolio analysis can be done at two levels. At corporate level, you compare business units and allocate money across them. At SBU level, you compare brands within one business unit, and that is exactly what you do in Markstrat.",
          cardh=400),
    formula('The two axes of the BCG matrix', 'RMS = my market share ÷ share of the largest competitor', [
        {'text': 'If you lead: divide by the no. 2 → RMS > 1', 'at': 2},
        {'text': 'Horizontal cut-off: RMS = 1', 'at': 3},
        {'text': 'Vertical axis: segment growth next period', 'at': 4}],
        "The BCG matrix uses two axes. Horizontally, relative market share, or RMS: your share divided by the share of your largest competitor. If you are the leader, divide by the number two, so your RMS is above one. The cut-off is an RMS of one. Vertically, the growth of the market, with the next-period growth as cut-off.",
        fsize=70),
    chart('Four quadrants, four strategies', {'kind': 'bcg', 'cut': 10, 'ymin': -10, 'ymax': 30, 'quads': [
        {'name': 'Star', 'text': 'High growth, high share: invest to maintain', 'color': 0},
        {'name': 'Question mark', 'text': 'High growth, low share: invest heavily or divest', 'color': 1},
        {'name': 'Cash cow', 'text': 'Low growth, high share: milk it', 'color': 2},
        {'name': 'Dog', 'text': 'Low growth, low share: harvest or divest', 'color': 3}]},
        "This gives four quadrants. Stars have high growth and high relative share: invest to keep them. Question marks grow fast but have a low share: invest heavily, or divest. Cash cows have low growth and high share: milk them to fund the others. Dogs have low growth and low share: harvest or divest.",
        sub='The RMS axis is reversed: high share on the left'),
    cards('Two assumptions behind the BCG', [
        c('Experience effect', 'A high share means more cumulative volume, so lower costs'),
        c('Product life cycle', 'Growing markets consume cash; mature markets generate it')],
          "The BCG rests on two assumptions. First, the experience effect: a high share means more cumulative volume, and so lower costs. Second, the product life cycle: growing markets consume cash, while mature markets generate it.",
          cardh=360),
    steps('The BCG exercise in six steps', ['Identify the segment each brand targets', 'Find its growth for the next period', 'Calculate each relative market share',
                                            'Draw the bubbles: size = contribution', 'Comment on portfolio health', 'Recommend a future for the SBU'],
          "In the exercise, follow six steps. Identify the segment each brand targets. Find the growth of those segments for the next period. Calculate the relative market share of each brand. Draw the bubble chart, where bubble size is the contribution. Comment on the health of the portfolio. And make recommendations for the business unit."),
    chart('Exercise: team M in period 7', {'kind': 'bcg', 'cut': 6.5, 'ymin': -15, 'ymax': 20, 'brands': [
        {'name': 'MOVE', 'note': 'Millennials · RMS 4.92 · +7.1%', 'rms': 4.92, 'g': 7.1, 'c': 45234, 'color': 0, 'at': 2},
        {'name': 'MOST', 'note': 'Gen-Z · RMS 0.42 · +12.2%', 'rms': 0.42, 'g': 12.2, 'c': 11634, 'color': 1, 'at': 3},
        {'name': 'MOOD', 'note': 'Professionals · RMS 0.56 · −8.2%', 'rms': 0.56, 'g': -8.2, 'c': 10455, 'color': 2, 'at': 4}]},
        "Here is the course exercise: team M in period seven. The market grows by six and a half percent, our cut-off. MOVE dominates the Millennials with an RMS of almost five: a star, close to becoming a cash cow. MOST is a question mark on Gen-Z, with an RMS of zero point four two. MOOD is a dog, on the shrinking Professionals segment.",
        sub='Bubble size = contribution'),
    statement('MOVE brings about two thirds of the contribution: an unbalanced portfolio', 'Defend MOVE · invest in MOST · harvest or divest MOOD',
              "The diagnosis: MOVE brings about two thirds of the contribution, so the portfolio is unbalanced. The recommendation: defend MOVE, invest in MOST, because Gen-Z will grow fast, and harvest or divest MOOD."),
    grid('Step 4: the Ansoff matrix', [
        c('Market penetration', 'Lower the price, move closer to the ideal point, advertise more'),
        c('Product development', 'A new product for your market, through an R&D project'),
        c('Market development', 'An existing product on a new segment, if needs are close'),
        c('Diversification', 'New product, new market: the riskiest, heavy R&D, premium price')],
         "Step four: choose a growth strategy with the Ansoff matrix. Market penetration sells existing products to existing markets: lower the price, move closer to the ideal point, or advertise more. Product development creates a new product for your current market, through an R&D project. Market development takes an existing product to a new segment, which only works if expectations are close. Diversification means a new product for a new market: the riskiest option, with heavy R&D and a premium price.",
         cols=['Existing products', 'New products'], rows=['Existing markets', 'New markets']),
    cards('Step 5: choose a targeting strategy', [
        c('Undifferentiated', 'One product for the whole market', at=2),
        c('Differentiated', 'One product designed for each segment, like Colgate', at=3),
        c('Focused', 'A single segment, like Louis Vuitton', at=4)],
          "Step five starts with segmentation: needs differ, so one product cannot serve everyone well. Then you choose a targeting strategy. Undifferentiated marketing offers one product to the whole market. Differentiated marketing designs a product for each segment, like Colgate. Focused marketing serves a single segment, like Louis Vuitton in luxury.",
          cardh=380),
    cards("Positioning: a distinctive place in the customer's mind", [
        c('Coca-Cola', 'Happiness, sharing, tradition', at=2),
        c('Coca-Cola Light', 'Fashion and glamour', at=3),
        c('Coca-Cola Zero', 'Sport, real taste, zero calories', at=4)],
          "Positioning means designing your offer to occupy a distinctive place in the target customer's mind. Coca-Cola is a perfect example. Classic Coca-Cola stands for happiness, sharing and tradition. Coca-Cola Light was built on fashion and glamour. Coca-Cola Zero speaks of sport and real taste with zero calories. Same category, three distinct positions.",
          sub='Tool: perceptual maps', cardh=340),
    steps('Step 6: the marketing plan', ['Executive summary', 'Mission and SMART objectives', 'Analysis: SWOT, portfolio, Ansoff',
                                         'STP for each SBU', 'Marketing mix', 'Evaluation and control'],
          "Step six is the marketing plan, which ties everything together. It opens with an executive summary. Then the mission and SMART marketing objectives. Then the analysis: SWOT, portfolio and product-market strategies. Then segmentation, targeting and positioning for each SBU. Then the marketing mix. And finally, evaluation and control."),
    steps('The linear economy', [{'title': 'Take', 'text': 'Extract resources', 'at': 2}, {'title': 'Make', 'text': 'Produce', 'at': 3},
                                 {'title': 'Use', 'text': 'Consume', 'at': 4}, {'title': 'Waste', 'text': 'Dispose', 'at': 5, 'hl': True}],
          "Let's end with the circular economy. The dominant model is linear. We take resources from the planet. We make products. We use them. And then we waste them.",
          sub='The dominant model today', flow=True),
    cards('The circular economy closes the loop', [
        c('Reuse', 'Keep products in use'), c('Repair', 'Extend their life'),
        c('Refurbish', 'Remanufacture them'), c('Recycle', 'Recover the materials')],
          "The circular economy closes the loop instead. Products are reused. They are repaired. They are refurbished or remanufactured. And materials are recycled. Its impact is measured over the whole life cycle, with a Life Cycle Assessment.",
          sub='Environmental + economic pillars of sustainability', cardh=320),
    cards('Circular Markstrat: four axes', [
        c('Strategic actions', 'R&D on products and circular initiatives'),
        c('Company performance', 'The eco-score is half of your SPI'),
        c('Market pressure', 'Segments expect more circularity and punish greenwashing'),
        c('Government pressure', 'Eco-taxes, eco-bonus and eco-malus')],
          "In Circular Markstrat, circularity works along four axes. Strategic actions: R&D on your products, and circular initiatives for the whole firm. Company performance: the eco-score counts for half of your SPI. Market pressure: segments expect more circularity over time, and punish greenwashing. Government pressure: eco-taxes, plus an eco-bonus or an eco-malus based on your eco-score.",
          cardh=440),
    statement('Know where each brand stands, then choose how to grow', 'BCG → Ansoff → STP → marketing plan',
              "To sum up: the BCG matrix shows where each brand stands, the Ansoff matrix tells you how to grow, and STP decides who you serve and how you are perceived. Next session, we enter the Circular Markstrat world."),
]

# ---------------------------------------------------------------- Session 3
s3 = [
    title('Inside Circular Markstrat', 'Session 3 · Eco-score, segments, channels, pricing and budget',
          "Welcome to session three. Today you discover the Circular Markstrat world: the eco-score, greenwashing, the five segments, the channels and media, and the key tactical decisions, from production to budget."),
    formula('How your eco-score is built', 'Firm eco-score = Σ (units sold × brand eco-score) + initiatives boost', [
        {'text': 'Brand eco-score: physical attributes like durability', 'at': 1},
        {'text': 'Boost: circular initiatives at company level', 'at': 3},
        {'text': 'Used by the government for eco-bonus or eco-malus', 'at': 4}],
        "Your eco-score is computed by an external certified organisation. Each brand has an eco-score based on its physical attributes, like durability or carbon footprint. These scores are weighted by the units each brand sells. Then circular initiatives add a boost at company level. And the government uses this score to give an eco-bonus or an eco-malus.",
        fsize=58),
    cards('Two ways to greenwash', [
        c('Exaggerated claims', 'Advertising objectives far from what your products really are', tag='Communication', tagcolor=RED),
        c('Initiatives with poor products', 'Circular initiatives while your brands score badly on circularity', tag='Initiatives', tagcolor=RED)],
          "Be careful with greenwashing, which happens in two ways. First, exaggerated circular claims in your advertising. Second, circular initiatives while your products are poor on circular attributes. The result: the communication fails, can even backfire, and the initiatives lose their effect.",
          sub='Result: failure, backlash, or zero effect', cardh=380),
    cards('The Sonite market', [
        c('Product category', 'The Sonite', num='1'), c('Brands per firm, at most', 'At the same time', num='5'),
        c('Attributes per brand', 'From processing power to repairability', num='8'), c('Competing firms', 'For 80 million consumers', num='6')],
          "The market is simple on paper. There is one product category, the Sonite. Each firm can sell up to five brands at the same time. Each brand is defined by eight attributes, from processing power to repairability. Up to six firms compete for eighty million consumers.",
          cardh=400, big=True),
    cards('Five segments', [
        c('Professionals', 'High performance and quality', tag='Price = quality'),
        c('Baby Boomers', 'Performance, specialty stores', tag='Fairly price-sensitive'),
        c('Gen-X', 'Premium; largest at the start, slow growth', tag='Premium'),
        c('Millennials', 'Value for money, not loyal, strong growth', tag='Value'),
        c('Gen-Z', 'Performance, convenience, circularity', tag='Very price-sensitive', hl=True)],
          "Consumers fall into five segments. Professionals want high performance and quality, and see a high price as a sign of quality. Baby Boomers want performance, buy in specialty stores, and are fairly price-sensitive. Gen-X likes premium products; it is the largest segment at the start, but it grows slowly. Millennials want value for money, compare a lot and are not loyal. Gen-Z values performance, convenience and circularity, and is very price-sensitive.",
          cardh=440),
    cards('Four distribution channels', [
        c('Specialty stores', 'Service and technical advice, high-end'),
        c('Mass merchandisers', 'Low prices, high volumes'),
        c('Pure online players', 'Convenience; more important in 5 to 10 years'),
        c('eStore', 'Your own shop: direct sales, best margin', hl=True)],
          "Sonites are sold through four channels. Specialty stores offer service and technical advice. Mass merchandisers sell at low prices and in high volumes. Pure online players offer convenience, and will matter more and more. And the eStore is your own online shop, with direct sales and the best margin.",
          cardh=400),
    cards('Five media categories', [
        c('Online owned', 'Website, apps, your social accounts'), c('Online paid', 'Display, search ads, influencers'),
        c('Online earned', 'Reviews and word of mouth'), c('Offline mass', 'TV, radio, press'),
        c('Offline outdoor', 'Billboards, transport, events')],
          "Advertising runs on five media categories. Owned media are your own website, apps and social accounts. Paid media are display, search ads and influencers. Earned media are reviews and word of mouth created by consumers. Mass media are TV, radio and press. Outdoor media reach people outside their homes, like billboards and events.",
          cardh=360),
    cards('Production planning: ±20% flexibility', [
        c('Plan 150K → produce 124K', 'No lost sales, no inventory', tag='Ideal', tagcolor=GREEN, at=3, hl=True),
        c('Plan 80K → produce 96K', '28,000 lost sales', tag='Too low', tagcolor=RED, at=4),
        c('Plan 200K → produce 160K', '36,000 units left in inventory', tag='Too high', tagcolor=AMBER, at=5)],
          "Production planning is a key decision. You set a plan for each brand, and actual production adjusts automatically by up to twenty percent to real demand. Say demand is one hundred fifty-four thousand units, with thirty thousand in stock. With a plan of one hundred fifty thousand, production drops to one hundred twenty-four thousand: no lost sales, no inventory. Plan only eighty thousand, and production rises to ninety-six thousand at most: you lose twenty-eight thousand sales. Plan two hundred thousand, and production falls only to one hundred sixty thousand: thirty-six thousand units end up in inventory.",
          sub='Demand 154,000 units · beginning inventory 30,000', cardh=360),
    chart('From retail price to unit contribution', {'kind': 'waterfall', 'pre': '$', 'steps': [
        {'label': 'Retail price', 'value': 400, 'kind': 'start'},
        {'label': 'Distributor margin 40%', 'value': -160},
        {'label': 'Selling price', 'value': 240, 'kind': 'total'},
        {'label': 'Transfer cost', 'value': -123},
        {'label': 'Unit contribution', 'value': 117, 'kind': 'total', 'hl': True}]},
        "Now pricing. You set a recommended retail price every year, say four hundred dollars. In a specialty store, the distributor keeps a forty percent margin, one hundred sixty dollars. You sell to the store at two hundred forty dollars. Your transfer cost is one hundred twenty-three dollars. So your unit contribution is one hundred seventeen dollars.",
        sub='Specialty store example'),
    chart('Unit contribution by channel', {'kind': 'bars', 'pre': '$', 'items': [
        {'label': 'Specialty stores', 'value': 117}, {'label': 'Mass merchandisers', 'value': 129},
        {'label': 'Pure online players', 'value': 143}, {'label': 'eStore', 'value': 197, 'hl': True}]},
        "The same brand earns a different contribution in each channel. In specialty stores, one hundred seventeen dollars. In mass merchandisers, one hundred twenty-nine. With pure online players, one hundred forty-three. And in your own eStore, one hundred ninety-seven dollars, the best margin, because there is no distributor.",
        sub='Retail price $400 · transfer cost $123'),
    formula('Advertising', 'Share of voice = my advertising ÷ total industry advertising', [
        {'text': 'Media budget = quantity: space and time', 'at': 2},
        {'text': 'Research budget = quality of the message', 'at': 3},
        {'text': 'Advertising is about brands, not the company', 'at': 4}],
        "Advertising builds awareness and demand, and can even create a barrier to entry. A useful indicator is the share of voice: your advertising budget divided by the whole industry's. The media budget buys quantity: space and time. The research budget buys quality: a more persuasive message. And remember: in Markstrat, advertising is about brands, not about the company.",
        fsize=64),
    chart('The purchase funnel: SOFT', {'kind': 'bars', 'suf': '%', 'max': 100, 'track': True, 'rowh': 84, 'barh': 40, 'items': [
        {'label': 'Awareness', 'value': 55, 'at': 2}, {'label': 'Consideration', 'value': 31, 'at': 3}, {'label': 'Preference', 'value': 23, 'at': 4},
        {'label': 'Purchase intention', 'value': 18, 'at': 5}, {'label': 'Market share', 'value': 17, 'at': 6},
        {'label': 'Loyalty', 'value': 4, 'at': 7}, {'label': 'Advocacy', 'value': 1, 'at': 8}]},
        "Initiatives and advertising work on the purchase funnel. Here is SOFT. Fifty-five percent of consumers are aware of it. Thirty-one percent consider it. Twenty-three percent prefer it. Eighteen percent intend to buy it. Seventeen percent actually buy it. Four percent are loyal. And only one percent recommend it."),
    cards('The Marketing Powerhouse', [
        c('Marketing', 'Product placement, extended warranty'),
        c('Digital', 'Influencers, retargeting, data analytics'),
        c('Circular', 'Recycling, renewable energy, packaging. Also boosts the eco-score.', hl=True)],
          "The Marketing Powerhouse lets you run up to three initiatives per year, each with an effect for one year. Marketing initiatives include product placement and extended warranty. Digital initiatives include influencers, retargeting and data analytics. Circular initiatives, like recycling or renewable energy, also boost your eco-score.",
          sub='Up to 3 initiatives per year · effect for one year', cardh=360),
    formula('Your marketing budget', 'Budget = 20% of last year’s EBT', [
        {'text': 'Minimum $10M · maximum $20M', 'at': 2},
        {'text': 'Plus any loan or adjustment from the instructor', 'at': 3},
        {'text': 'Budget deviation must stay ≥ 0', 'at': 4}],
        "How much can you spend? Your marketing budget is twenty percent of last year's earnings before taxes. It is at least ten million dollars, and at most twenty million. The instructor can add a loan or adjust it. Whatever you do, your budget deviation must never be negative."),
    steps('Reading the P&L', [
        {'title': 'Revenues', 'text': 'Sales in dollars'},
        {'title': 'Contribution before marketing', 'text': '− cost of goods, inventory'},
        {'title': 'Contribution after marketing', 'text': '− advertising, distribution'},
        {'title': 'Earnings before taxes', 'text': '− studies, R&D, initiatives, interest', 'hl': True}],
          "Finally, read your P and L from top to bottom. Start with revenues. Subtract the cost of goods sold and inventory costs to get the contribution before marketing. Subtract advertising and distribution to get the contribution after marketing. Then subtract market research, R&D, initiatives and interest to reach earnings before taxes.",
          flow=True, chiph=300),
    statement('Data → information → strategy', 'No major change in the first round · check budget and warnings',
              "One last piece of advice: turn data into information, and information into strategy. Make no major change in the first round, check your budget and your warnings, and meet the deadlines."),
]

# ---------------------------------------------------------------- Session 4
s4 = [
    title('Positioning and R&D', 'Session 4 · Perceptual maps, perceptual objectives, R&D projects',
          "Welcome to session four. Success in Markstrat depends on how well you develop and position your brands. We will read perceptual maps, reposition with advertising, work with R&D, and look at the experience curve."),
    statement('Consumers buy what they perceive', 'Perceptions can be distorted compared with reality',
              "Start with one idea. You see your brands attribute by attribute, with technical data. Consumers see them globally and subjectively, and their perceptions can be distorted."),
    cards('Two maps of perceptions', [
        c('MDS map', 'Needs: Economy, Performance, Convenience, Circularity. From −20 to +20. Dimensions derived from similarities.', tag='Strategy'),
        c('Semantic scales', 'Perceived attributes, like price or durability. From 1 to 7. Dimensions given to respondents.', tag='R&D design')],
          "Two studies measure perceptions. The MDS map shows needs, Economy, Performance, Convenience and Circularity, on a scale from minus twenty to plus twenty, with dimensions derived from perceived similarities. Semantic scales show perceived attributes, like price or durability, from one to seven, with dimensions given to respondents.",
          cardh=420),
    chart('Positioning is long-term thinking', {'kind': 'map', 'xname': 'Economy', 'yname': 'Performance', 'points': [
        {'name': 'Your brand', 'x': -9, 'y': 2, 'kind': 'brand', 'at': 0},
        {'name': 'Ideal today', 'x': 2, 'y': 9, 'kind': 'ideal', 'color': S[1], 'at': 1, 'anchor': 'r'},
        {'name': 'Ideal in 2–3 periods', 'x': 11, 'y': 13, 'kind': 'ideal', 'color': S[2], 'at': 2}],
        'arrows': [{'from': [2, 9], 'to': [11, 13], 'color': S[1], 'at': 2, 'start': 58, 'end': 62}]},
        "Positioning is long-term thinking. Here is a segment's ideal point today. Needs change, so in two or three periods it will be somewhere else. Aim at that future position, not at today's. Also watch new segments, competitor entries and pressure on margins.",
        sub='Illustration on the MDS map'),
    cards('Two levers to reposition', [
        c('Advertising', 'Changes the perception. Small moves, but immediate.', tag='Perception'),
        c('R&D', 'Changes the product itself. Large moves, at least one period.', tag='Physical product', hl=True)],
          "You have two levers to reposition a brand. Advertising changes the perception: small moves, but immediate. R&D changes the product itself: large moves, but it takes at least one period.",
          cardh=380),
    chart('A perceptual objective', {'kind': 'map', 'xname': 'Economy', 'yname': 'Performance', 'points': [
        {'name': 'Perceived today (5, 5)', 'x': 5, 'y': 5, 'kind': 'ghost', 'at': 1, 'anchor': 'r'},
        {'name': 'Objective (12, 11)', 'x': 12, 'y': 11, 'kind': 'brand', 'at': 2}],
        'arrows': [{'from': [5, 5], 'to': [12, 11], 'at': 3}]},
        "Advertising repositions through perceptual objectives. Here, a brand is perceived at five on Economy and five on Performance. It targets the Professionals, so the objective is twelve and eleven. The advertising message will push perceptions in that direction.",
        sub='Target: Professionals'),
    steps('Setting it in four steps', ['Significant budget + 10–15% in research', 'Choose the scale: semantic or MDS', 'Choose up to 2 dimensions', 'Enter the target coordinates'],
          "Setting it takes four steps. Give the brand a significant advertising budget, with ten to fifteen percent in research. Choose the scale, semantic or MDS. Choose up to two dimensions; one is often clearer. Enter the coordinates of the target point. But stay realistic: an objective far from reality, especially on circularity, is greenwashing.",
          sub='Too far from reality = greenwashing'),
    grid('From needs to characteristics', [
        c('Economy', 'Price', color=S[0]), c('Performance', 'Processing power, display size', color=S[1]),
        c('Convenience', 'Design, battery life', color=S[2]), c('Circularity', 'Carbon footprint, recycled materials, durability, repairability', color=S[3])],
         "To work with R&D, translate needs into characteristics. Economy depends on price. Performance depends on processing power and display size. Convenience depends on design and battery life. Circularity depends on carbon footprint, recycled materials, durability and repairability."),
    cards('When to call on R&D', [
        c('Launch a new brand', 'On a segment you do not target yet'),
        c('Modify a brand', 'Its characteristics no longer match expectations'),
        c('Reduce costs', 'Same product, lower unit cost')],
          "Call on R&D in three situations. To launch a brand on a segment you do not target yet. To modify a brand whose characteristics no longer match expectations. Or to reduce the unit cost of an existing product.",
          cardh=360),
    steps('An R&D project needs four inputs', ['A name: P + O + …, like POMOVE2', 'The physical characteristics', 'The base cost', 'A budget to finish the project'],
          "An R&D project needs four inputs. A name starting with P and O, like POMOVE2. The physical characteristics you want. The target base cost. And a budget large enough to finish the project. To pick characteristics, copy the best-placed leader, or interpolate from the semantic scales.",
          sub='Characteristics: copy the leader or interpolate'),
    cards('How much will it cost?', [
        c('Online query', 'Up to 5 per period. Often overestimates, by up to about 15%.', tag='Free · immediate'),
        c('Feasibility study', 'Accurate budget and minimum base cost, but slow.', tag='$100K · one year')],
          "How much will it cost? An online query is free and immediate, up to five per period, but often overestimates the budget by up to fifteen percent. A feasibility study costs one hundred thousand dollars and takes a year, but it is accurate.",
          cardh=360),
    cards('Launch or modify?', [
        c('New name', 'Easier positioning, but awareness starts from zero', tag='Launch'),
        c('Same name', 'Awareness kept, but repositioning is harder', tag='Modify'),
        c('Obsolete inventory', 'Sold to the trading company at about 80% of its cost', tag='Watch out', tagcolor=AMBER)],
          "A finished project can launch a new brand or modify an existing one. A new name makes positioning easier, but awareness starts from zero. Keeping the same name keeps awareness, but repositioning is harder. And when you modify or withdraw a brand, the leftover stock is sold to the trading company at about eighty percent of its cost.",
          cardh=380),
    chart('The experience curve', {'kind': 'line', 'pre': '$', 'ymin': 80, 'ymax': 160, 'draw': 6.5,
                                    'x': ['100K', '200K', '400K', '600K', '800K'], 'xnum': [100, 200, 400, 600, 800],
                                    'series': [{'name': 'Transfer cost', 'values': [150, 127, 108, 100, 92], 'color': 0, 'at': 1}],
                                    'notes': [{'i': 0, 'text': '$150', 'at': 2, 'dy': -66, 'anchor': 'l', 'dx': 10},
                                              {'i': 1, 'text': '−15%', 'at': 3, 'dx': 40, 'dy': -70},
                                              {'i': 4, 'text': '$92', 'at': 4, 'anchor': 'r', 'dy': -66}]},
          "Costs also fall on their own. This is the experience curve: each time cumulative production doubles, the unit cost drops by about fifteen percent. At one hundred thousand units, a Sonite costs one hundred fifty dollars. At two hundred thousand, about one hundred twenty-seven. At eight hundred thousand, about ninety-two. A cost-reduction project starts a new, lower curve, so always compare it with this free experience effect.",
          sub='Transfer cost vs cumulative production'),
    steps('The progress report: 3 pages max', ['Situation analysis: SWOT', 'BCG matrix and a strategy per brand',
                                                'SMART objectives: SPI, shares, contribution', 'Long-term strategy: targeting and positioning'],
          "Now you are ready for the progress report, three pages maximum. Start with the situation analysis and a SWOT. Add the BCG matrix with a strategy for each brand. Set SMART objectives for the SPI, market shares and contribution. And describe your long-term strategy: targeting and positioning, based on the Ansoff matrix."),
    chart('Your game: why long-term thinking matters', {'kind': 'line', 'ymin': 600, 'ymax': 1400, 'draw': 4,
                                                        'x': ['P0', 'P1', 'P2', 'P3', 'P4'],
                                                        'series': [{'name': 'SPI', 'values': [600, 988, 1269, 1101, 914], 'color': 0, 'at': 1}],
                                                        'notes': [{'i': 2, 'text': 'Peak 1,269', 'at': 2}, {'i': 4, 'text': '914', 'at': 3, 'anchor': 'r', 'dy': -60}]},
          "Your own game shows why long-term thinking matters. MOZAIK's SPI rose from six hundred to a peak of one thousand two hundred sixty-nine in period two. Then MOVE, never modified, lost ground as ideal points moved and competitors arrived. By period four, the SPI was down to nine hundred fourteen.",
          sub='MOZAIK · Share Price Index'),
    statement('Aim where the ideal point is going', 'Advertising for small moves · R&D for big ones',
              "To sum up: read the maps, aim where the ideal point is going, and choose the right lever, advertising for small moves, R&D for big ones. Good luck with your decisions and with the MCQ."),
]

def clean(sc):
    return {k: v for k, v in sc.items() if v is not None}

spec = {
    'title': 'Marketing Strategy · session videos', 'subtitle': 'One explainer per session',
    'voice': 'en-US-AndrewNeural', 'rate': '+5%', 'animation': 'smooth', 'footer': 'Marketing Strategy · revision',
    'videos': [
        {'id': 'session-1', 'title': 'Session 1 · Strategy, goals and SWOT', 'eyebrow': 'Session 1 · Introduction to marketing strategy', 'scenes': [clean(s) for s in s1]},
        {'id': 'session-2', 'title': 'Session 2 · Portfolio, Ansoff and STP', 'eyebrow': 'Session 2 · Portfolio, Ansoff, STP', 'scenes': [clean(s) for s in s2]},
        {'id': 'session-3', 'title': 'Session 3 · Inside Circular Markstrat', 'eyebrow': 'Session 3 · Circular Markstrat, Introduction I', 'scenes': [clean(s) for s in s3]},
        {'id': 'session-4', 'title': 'Session 4 · Positioning and R&D', 'eyebrow': 'Session 4 · Positioning and R&D', 'scenes': [clean(s) for s in s4]},
    ],
}
here = os.path.dirname(os.path.abspath(__file__))
json.dump(spec, open(os.path.join(here, 'spec.json'), 'w'), ensure_ascii=False, indent=1)
words = {v['id']: sum(len(s['narration'].split()) for s in v['scenes']) for v in spec['videos']}
print(words, {k: round(w / 150, 1) for k, w in words.items()})
