"""Case files 14-28: 2015-2025. See briefings_a.py for the field guide."""

FRB = "https://www.federalreservehistory.org/essays/"
WIKI = "https://en.wikipedia.org/wiki/"
WHO = "https://www.who.int/emergencies/diseases/novel-coronavirus-2019/situation-reports/situation-reports-archive"
FED = "https://www.federalreserve.gov/newsevents/pressreleases/"
BLS = "https://www.bls.gov/news.release/archives/"

CASES_B = {
    "NM-14": dict(
        era="V · Central banks, surprises and calm trades, 2015–2018",
        title="The Swiss franc shock: a central bank abandons its promise",
        headlines=[
            "Since September 2011 the Swiss National Bank has promised to buy unlimited foreign currency to keep the franc from rising above 1.20 per euro.",
            "The European Central Bank is widely expected to announce large-scale bond purchases next week, which would weaken the euro and make the Swiss task harder.",
            "In December the Swiss central bank introduced a negative deposit rate and officials described the minimum exchange rate as the cornerstone of their policy.",
        ],
        background=(
            "Switzerland’s currency is a traditional safe haven, so money flows in during crises and pushes the franc up. A strong franc hurts exporters. "
            "To stop that, the Swiss National Bank created francs and sold them to buy euros, ballooning its balance sheet to roughly the size of the country’s annual output. "
            "This case is quoted in francs per US dollar, so if the franc becomes stronger the number falls."
        ),
        bear="If the central bank stops defending the franc, the franc would jump and the francs-per-dollar number would drop.",
        bull="The central bank has repeated that it will hold the floor, and the number has stayed in a narrow range for years.",
        question="A calm price is held in place by a promise. What would the central bank have to give up to keep it going, and who would notice first?",
        term=("Gap risk", "The danger that a price jumps from one level to another without trading at the prices in between, so stop-loss orders cannot protect you."),
        story=(
            "On January 15 the Swiss National Bank scrapped the euro floor without warning and cut its deposit rate to −0.75%. The franc surged. In this data the francs-per-dollar number fell 12.2% in a day, "
            "and against the euro the franc briefly gained as much as 30%."
        ),
        mechanism=(
            "Because the franc had been steady for years, many traders had built leveraged positions assuming it would stay that way. When the floor vanished, prices gapped through their stop-loss levels, "
            "leaving some brokers with losses larger than their clients’ deposits."
        ),
        aftermath=(
            "Several currency brokers failed or needed rescue, and Swiss stocks dropped about 9% in a day. Borrowers with franc-denominated mortgages in Poland and elsewhere faced sharply higher repayments."
        ),
        lesson="Stable prices can mean stable policy, not stable fundamentals. When a promise ends, the adjustment can be instantaneous. Leverage is dangerous when prices are likely to gap.",
        quiz=("Why did some currency brokers lose more than their customers had deposited?",
              ["Because customers refused to pay fees.",
               "Because the price jumped past stop-loss levels with no trading in between, creating losses larger than margin.",
               "Because the franc was pegged to gold.",
               "Because the central bank charged them penalties."],
              1,
              "A stop-loss order sells at the next available price. In a gap, that price can be far beyond the intended level."),
        sources=["https://www.snb.ch/en/publications/communication/press-releases/2015/pre_20150115"],
    ),
    "NM-15": dict(
        era="V · Central banks, surprises and calm trades, 2015–2018",
        title="Brexit: the UK votes to leave the European Union",
        headlines=[
            "Polling stations closed at 10 p.m. in the UK’s referendum on EU membership. Final polls showed a very close race, with several pointing to a narrow Remain win. Betting markets put the chance of Remain at roughly nine in ten.",
            "The pound rallied for weeks ahead of the vote as traders expected Remain to prevail. The Bank of England had said it was ready to provide extra funds to banks if needed.",
            "Overnight, early local results came in more favourable to Leave than expected. By morning Leave had won with 51.9% of the vote, and the Prime Minister said he would resign.",
        ],
        background=(
            "A referendum is a rare event risk: a single vote that can change the trade rules and legal framework for the world’s fifth-largest economy. "
            "Because markets had assumed Remain would win, the outcome was a surprise. This case is quoted in US dollars per British pound, so a lower number means a weaker pound."
        ),
        bear="A result no one priced in could trigger a big sell-off in the pound as traders reassess the UK’s trade and growth outlook.",
        bull="Central banks promised support and the pound had already given up some gains before the vote. The move might be less than feared.",
        question="If the market expected one outcome, what determines how far prices move when the opposite happens?",
        term=("Event risk", "The chance that a scheduled or unexpected event, such as an election, vote or announcement, will change prices sharply."),
        story=(
            "The pound fell about 7.8% against the dollar by midday in New York, its biggest one-day drop in modern history, and traded at a 31-year low. The S&P 500 lost 3.6%. "
            "By the end of the year the pound was around 1.23 dollars, about a sixth below its pre-vote level."
        ),
        mechanism=(
            "A price moves in proportion to how surprised the market is. When a 10% chance event occurs, traders must reprice everything at once. "
            "A weaker pound also raises the cost of imported goods, which later contributed to higher UK inflation."
        ),
        aftermath=(
            "The Bank of England cut rates and expanded asset purchases. The UK’s long negotiation over its exit dominated markets for years, and sterling stayed lower. "
            "Many analysts noted how misleading opinion polls and betting odds can be."
        ),
        lesson="What matters is the gap between what was expected and what happened. Prices already include the consensus guess, so a surprise creates the move.",
        quiz=("Why was the pound’s drop so large on referendum day?",
              ["Leave was widely expected to win.",
               "Markets had priced in a high chance of Remain, so the opposite outcome forced a big repricing.",
               "The Bank of England raised interest rates.",
               "Traders were on holiday."],
              1,
              "The size of a reaction depends on surprise. The more confident the market was in one outcome, the larger the move when it was wrong."),
        sources=[WIKI + "2016_United_Kingdom_European_Union_membership_referendum"],
    ),
    "NM-16": dict(
        era="V · Central banks, surprises and calm trades, 2015–2018",
        title="Volmageddon: when the calm trade blew up",
        headlines=[
            "The January jobs report showed 200,000 new jobs and a 2.9% rise in average hourly earnings from a year earlier, the fastest since 2009.",
            "The yield on the 10-year Treasury rose to about 2.84%, its highest in four years. The Dow fell 666 points on Friday and the S&P 500 lost 2.1%.",
            "The VIX spent most of 2017 near record lows. Billions of dollars are invested in products that profit when volatility stays low. Jerome Powell starts Monday as the new Fed chair.",
        ],
        background=(
            "The VIX measures how much volatility options traders expect. After years of rising prices and low volatility, some funds sold volatility to collect small, steady premiums, a bit like selling insurance. "
            "A few exchange-traded products were built to deliver the inverse of the VIX and had attracted many individual investors. If volatility jumped, those products could lose nearly everything very quickly."
        ),
        bear="Faster wage growth can raise rate expectations. If volatility surges, funds betting on calm must buy it back at any price, which pushes it even higher.",
        bull="The economy is strong, earnings are good, and after a sharp one-day drop the market often settles.",
        question="Friday’s 2.1% drop was large for this period. If many investors are short volatility, what happens to the VIX when they all need to cover?",
        term=("Short volatility", "A strategy that profits when markets stay calm and loses heavily when they do not. It has the same payoff pattern as selling insurance."),
        story=(
            "On Monday the S&P 500 fell 4.1% and the Dow lost about 1,175 points, then its biggest one-day point drop. The VIX more than doubled from 17 to 37, its largest one-day jump ever, and after the close it surged higher. "
            "The most popular inverse-VIX note lost over 90% of its value in hours and was shut down."
        ),
        mechanism=(
            "These products had to buy volatility futures at the close to rebalance, and the larger the jump in volatility, the more they had to buy. "
            "That mechanical buying pushed volatility up further. A strategy that earned small gains for years lost everything in a day."
        ),
        aftermath=(
            "The S&P 500 fell about 10% in the next week and recovered its record in August. Regulators and investors paid more attention to complex products that conceal tail risk."
        ),
        lesson="A smooth return stream can hide a rare, catastrophic loss. Ask what happens in the bad scenario and how big your position is.",
        quiz=("A fund earns small steady gains by selling protection against market turbulence. What is its main risk?",
              ["Rare, large losses that can erase many months of gains.",
               "Missing out on large gains.",
               "Paying too much in taxes.",
               "Gains being too steady."],
              0,
              "This is negative skew: many small wins and rare large losses. The average outcome can look great right until the bad day arrives."),
        sources=[BLS + "empsit_02022018.htm", WIKI + "Volatility_(finance)"],
    ),
    "NM-17": dict(
        era="VI · The pandemic crash, 2020",
        title="Early COVID-19 outbreak fears",
        headlines=[
            "Health officials are tracking an outbreak that has spread well beyond its first epicentre. A global health emergency was declared three weeks ago.",
            "South Korea and Iran have reported rapid increases in cases, and a cruise ship is quarantined off Japan. Apple warned that iPhone supply would be affected.",
            "The S&P 500 closed at a record the previous day and the VIX is near 15, among the lowest readings of the past year.",
        ],
        background=(
            "Markets were at an all-time high, riding strong corporate earnings and low interest rates. A virus is not a financial event, but it can cut sales, close factories and strain supply chains. "
            "The challenge was that nobody knew how large or persistent the effects might be. When risk is unknown, a calm market can be a sign that investors have not yet considered it."
        ),
        bear="Travel and supply interruptions could lower company sales and earnings if the outbreak widens.",
        bull="Past outbreaks proved short-lived for markets, and central banks have room to help.",
        question="The VIX says options traders see little risk. Is that a signal of safety or of complacency?",
        term=("Supply chain", "The network of suppliers, factories and transport needed to make and deliver a product."),
        story=(
            "Friday’s fall was just 1.1%, but on the following Monday the S&P 500 dropped 3.4% as cases rose in Italy, and it kept falling. From the high on February 19 to the low on March 23, "
            "the index lost about 34%, the fastest slide of that size on record."
        ),
        mechanism=(
            "Exponential growth is not intuitive. A small number of cases can look harmless right up until they are not. Investors had to reprice the entire economy at the same time."
        ),
        aftermath=(
            "Governments closed businesses, central banks cut rates to near zero, and Congress passed a multi-trillion-dollar relief package. Stocks recovered the loss within about five months."
        ),
        lesson="Low volatility measures the recent past, not future risk. Calm periods are when it is cheapest to prepare.",
        quiz=("Why did a low VIX not mean markets were safe?",
              ["VIX measures expected volatility based on current options prices, so it can be low just before a shock.",
               "VIX only tracks oil prices.",
               "VIX is always wrong.",
               "VIX is set by the government."],
              0,
              "A low reading means investors were paying little for protection. It describes the mood of the market, not an absence of risk."),
        sources=[WHO],
    ),
    "NM-18": dict(
        era="VI · The pandemic crash, 2020",
        title="The March 2020 oil shock",
        headlines=[
            "Talks between major oil producers collapsed, and one big producer announced it would raise output and cut prices sharply. Crude oil is down roughly a quarter, its biggest one-day drop since 1991.",
            "Italy has extended a lockdown to the entire country. An energy agency has cut its forecast for world oil demand as travel and activity slow.",
            "US stock trading was halted for 15 minutes at the opening bell after a 7% drop triggered the exchange’s circuit breaker, the first since 1997. The 10-year Treasury yield has fallen to historic lows.",
        ],
        background=(
            "Oil prices depend on how much producers supply and how much buyers demand. In early March, demand was shrinking as the pandemic spread, and at the same moment producers began a price war, adding supply. "
            "Falling oil is bad for energy companies and their lenders, and good for fuel buyers, but in this case the fall also signalled how weak the global economy looked."
        ),
        bear="Lower oil prices can squeeze energy companies and the lenders that financed them, and signal weak demand.",
        bull="Cheaper fuel can lower some businesses’ costs, and after a 7.6% single-day drop prices can bounce back.",
        question="Check the oil exhibit. Is it moving with stocks? Which industries win from cheap fuel and which lose?",
        term=("Supply and demand", "Prices tend to fall when supply grows faster than what buyers want, and rise when demand outpaces supply."),
        story=(
            "The next day the S&P 500 rebounded 4.9%, one of the biggest daily gains of the period. But it was not a turning point: two days later it fell 4.9%, and the following day by 9.5%."
        ),
        mechanism=(
            "When uncertainty is extreme, daily moves become large in both directions. Volatility tends to cluster: large moves follow large moves, regardless of whether they are up or down."
        ),
        aftermath=(
            "In April 2020 the price of US crude briefly fell below zero. Oil producers cut output in a deal, and prices slowly recovered through 2021."
        ),
        lesson="After a very large drop, the next day’s range is wide in both directions. Volatility clusters, so sizing a forecast by recent swings is wise.",
        quiz=("What is volatility clustering?",
              ["Large moves tend to be followed by large moves, in either direction.",
               "Volatility is always constant.",
               "Prices only fall in clusters.",
               "Volatility only occurs on Mondays."],
              0,
              "Periods of turbulence persist. After a big move, expect more big moves, although direction is unpredictable."),
        sources=["https://www.iea.org/reports/oil-market-report-march-2020"],
    ),
    "NM-19": dict(
        era="VI · The pandemic crash, 2020",
        title="The COVID-19 crash and emergency Fed response",
        headlines=[
            "Health officials have classified the fast-spreading outbreak as a pandemic. US stocks fell 12% on Monday, the biggest one-day fall since 1987, even after weekend action.",
            "On Sunday the Federal Reserve cut its target rate to 0–0.25% and announced purchases of at least $700 billion in government and mortgage bonds. Other central banks agreed to make dollars easier to borrow.",
            "The VIX closed at 82.69, its highest ever closing level. Trading was halted at the open when stocks fell 7%.",
        ],
        background=(
            "Cutting rates can help households and companies borrow cheaply, but it cannot restore lost sales. The problem in a pandemic is both demand and supply, plus a rush for cash. "
            "Investors were selling everything, even safe bonds and gold, to raise dollars. A central bank can act as the lender of last resort to restore market functioning."
        ),
        bear="Emergency action can signal that the economic damage is unusually severe, and forced selling can overwhelm help.",
        bull="Cheaper financing and bond purchases could ease pressure on markets, and the VIX at a record high often coincides with a low.",
        question="Compare the final move with earlier moves. How would you distinguish a temporary bounce from a durable recovery?",
        term=("Quantitative easing", "When a central bank creates money to buy bonds, lowering longer-term interest rates and supporting market functioning."),
        story=(
            "The next day the S&P 500 rose 6.0%, and the low came on March 23, when the Fed pledged unlimited purchases and corporate bond support. The index reclaimed its February high by August 18, "
            "just five months after the low."
        ),
        mechanism=(
            "Markets seized up because everyone wanted cash at once. Fed purchases and dollar lending lines stopped the dash for cash from breaking the plumbing of the financial system."
        ),
        aftermath=(
            "Interest rates stayed near zero until 2022. Large stimulus, rapid vaccines and cheap money helped a rapid recovery, but also contributed to the inflation that followed."
        ),
        lesson="A central bank backstop does not remove the economic shock, but it can stop a panic from turning into a collapse. Extreme fear readings have often been close to turning points, though never reliably.",
        quiz=("What does quantitative easing do?",
              ["Raises taxes.",
               "The central bank creates reserves to buy bonds, lowering longer-term yields and supporting market functioning.",
               "It makes the dollar convertible into gold.",
               "It forces banks to close."],
              1,
              "QE injects money by purchasing bonds. It pushes down yields and helps markets function when private buyers are absent."),
        sources=[WHO, FED + "monetary20200315a.htm"],
    ),
    "NM-20": dict(
        era="VII · Inflation, war and crypto winter, 2022",
        title="Early 2022: markets reprice for rate hikes",
        headlines=[
            "A labour report showed 10.6 million job openings in November, and 4.5 million workers quit their jobs, a signal of how much leverage employees have.",
            "Consumer prices rose nearly 7% from a year earlier in November, the fastest pace in almost forty years. The Fed has said it will end its bond purchases sooner and expects to raise rates several times this year.",
            "The S&P 500 closed at a record high. The 10-year Treasury yield has risen to about 1.66%. The minutes of the Fed’s latest meeting are due out tomorrow afternoon.",
        ],
        background=(
            "For two years the Fed kept rates near zero and bought bonds to support the economy. Now inflation was running far above its 2% goal. "
            "To cool it, the Fed would need to raise rates and shrink its holdings. Growth companies, whose profits lie far in the future, are the most sensitive to higher rates because the discounting of distant profits matters more."
        ),
        bear="A tight jobs market makes it likely the Fed raises rates faster, which lowers the value of growth stocks.",
        bull="Strong hiring demand supports incomes and spending, and the market is at a record high with strong momentum.",
        question="Compare the five-session stock return with the change in the 10-year yield. How can the same jobs news support spending and raise borrowing costs?",
        term=("Tight labour market", "Employers struggle to fill jobs because workers are in short supply, which tends to raise wages."),
        story=(
            "Wednesday afternoon the Fed minutes revealed officials were discussing shrinking their balance sheet sooner and faster than expected. The S&P 500 fell 1.9% and the Nasdaq fell 3.3%. "
            "2022 became the worst year for the S&P 500 since 2008 (down about 19%) and the Nasdaq lost about a third."
        ),
        mechanism=(
            "A stock’s present value falls when the discount rate rises. A company expected to earn most of its profit in the distant future loses more value than one earning today."
        ),
        aftermath=(
            "Bonds also fell in 2022, which made it the worst year in decades for a traditional mix of stocks and bonds. The Fed raised rates from near zero to over 5% by mid-2023."
        ),
        lesson="Markets respond to expectations about policy. When rates are expected to rise, assets whose value depends on distant profits become less valuable.",
        quiz=("Why do higher expected interest rates hit growth stocks hardest?",
              ["Growth companies pay higher taxes.",
               "Their profits are far in the future, and higher discount rates reduce the present value of distant cash flows the most.",
               "They always have more debt.",
               "Growth stocks cannot be sold."],
              1,
              "Present value divides each future payment by (1 + rate) raised to the number of years. A larger rate shrinks far-off payments proportionally more."),
        sources=[BLS + "jolts_01042022.htm"],
    ),
    "NM-21": dict(
        era="VII · Inflation, war and crypto winter, 2022",
        title="Russia invades Ukraine: the market sleeps through the shock",
        headlines=[
            "Russia recognised two separatist regions of eastern Ukraine and ordered troops in. The US and European Union announced sanctions, and Germany halted approval of the Nord Stream 2 gas pipeline.",
            "Brent crude has climbed to about $99 a barrel, its highest since 2014. The S&P 500 is down more than 10% from its January record and the VIX is above 30.",
            "Early Thursday, before the US market opened, Russia announced a military operation in Ukraine. Explosions were reported across the country, and US stock futures dropped sharply.",
        ],
        background=(
            "Russia is one of the world’s biggest exporters of oil, natural gas, wheat and metals. A war involving it threatens supply and could push inflation higher, which was already a problem. "
            "But the US stock market has few direct links to Russia. After weeks of building tension, a lot of fear was already in prices."
        ),
        bear="Energy prices could spike, adding to inflation and forcing the Fed to act more aggressively, and a bigger war could follow.",
        bull="Fear had been building for weeks. When the feared event finally arrives, the worst-case uncertainty can fade and investors can buy.",
        question="Futures were down sharply before the open. If the worst news is already known, what could drive prices up?",
        term=("Priced in", "Investors trade on expectations before news arrives. A market reaction depends on what surprised them."),
        story=(
            "The S&P 500 was down as much as 2.6% in the morning but finished up 1.5%, and the Nasdaq gained 3.3%. Oil spiked above $100 for the first time since 2014, and Russia’s own stock exchange lost a third of its value before closing. "
            "European stocks fell nearly 4%."
        ),
        mechanism=(
            "A rebound on the day of an invasion seems odd, but the stock market is a forward-looking and probability-weighted mechanism. Investors had spent weeks buying protection. Once the event happened, they could take it off, "
            "and the sanctions announced were less severe than feared, at first."
        ),
        aftermath=(
            "The war pushed up energy and food prices worldwide and added to the inflation that drove the 2022 rate hikes. The S&P 500 would not reach a bottom until October. "
            "A rebound on day one did not mean the damage was over."
        ),
        lesson="Prices can rise on bad news when the feared outcome was already priced in. The headline matters less than whether it was better or worse than expected.",
        quiz=("Why might a stock market rise on the day a feared event happens?",
              ["Because bad news always helps stocks.",
               "Because investors had already priced in a lot of risk, and the news was no worse than the worst case.",
               "Because stock exchanges stop trading.",
               "Because oil prices fall during wars."],
              1,
              "Markets move on surprises relative to expectations. Fear before an event can already be reflected in prices."),
        sources=[WIKI + "Russian_invasion_of_Ukraine"],
    ),
    "NM-22": dict(
        era="VII · Inflation, war and crypto winter, 2022",
        title="The May 2022 inflation report",
        headlines=[
            "Consumer prices were up 8.6% from a year earlier in May, the fastest rise since 1981. Increases were broad, with shelter, gasoline and food all contributing.",
            "A closely watched survey showed US consumer sentiment at a record low. Reports say the Fed is considering a 0.75 percentage point rate rise at its meeting this week, the largest since 1994.",
            "The S&P 500 closed more than 20% below its January record, officially a bear market.",
        ],
        background=(
            "Inflation measures how fast the general price level rises. When it is high, the central bank tries to slow demand by raising interest rates. "
            "Investors had expected a 0.5 percentage point rise. The inflation report and press reports suggested a bigger step was possible, and the surprise pushed stock prices down."
        ),
        bear="Persistent inflation could lead to faster, larger rate increases and a risk of recession.",
        bull="The market has fallen sharply and may have priced in much of the bad news before the Fed acts.",
        question="Compare the last close with the prior range. What would have to happen for another decline of the same size?",
        term=("Bear market", "A fall of 20% or more from a recent peak. A fall of 10% is usually called a correction."),
        story=(
            "The S&P 500 slipped another 0.4% on Tuesday. On Wednesday the Fed raised rates by 0.75 points, and stocks rose 1.5%, seeing the news as clearer than the rumours. "
            "A summer rally followed, but the index made new lows in October."
        ),
        mechanism=(
            "When the future path of rates is uncertain, the market tends to fall ahead of the meeting. Once the decision arrives, the uncertainty is gone, and prices can rise even though the news is hawkish."
        ),
        aftermath=(
            "The Fed raised rates at every meeting until July 2023, taking its target to 5.25–5.50%. Inflation peaked at 9.1% in June 2022 and fell back through 2023."
        ),
        lesson="Resolving uncertainty can lift a market even when the news is not good. Fear of the unknown is itself a price.",
        quiz=("A bear market is conventionally defined as a decline of at least how much from a recent peak?",
              ["5%", "10%", "20%", "50%"],
              2,
              "A 20% decline from a high is the usual threshold. A 10% decline is called a correction."),
        sources=[BLS + "cpi_06102022.htm"],
    ),
    "NM-23": dict(
        era="VII · Inflation, war and crypto winter, 2022",
        title="The hot CPI print of September 2022",
        headlines=[
            "Consumer prices rose 0.1% in August, though gasoline prices fell, and 8.3% from a year earlier, slightly above forecasts.",
            "Prices excluding food and energy increased 0.6% over the month, double what economists expected, and the annual core rate rose to 6.3%.",
            "The S&P 500 fell about 4.3% on the day, its worst drop since June 2020, as traders raised their expectations for Fed rate rises.",
        ],
        background=(
            "Headline inflation includes food and fuel, which swing a lot. Core inflation excludes them to show the persistent trend. "
            "Cheaper gasoline kept the headline figure low, but rents, services and other categories were still rising quickly. "
            "Traders who hoped inflation had peaked had to rethink."
        ),
        bear="Broad price pressure can keep borrowing rates high for longer, which hurts stock valuations.",
        bull="A large sell-off can be followed by a rebound even if the inflation news remains unfavourable.",
        question="Why could stocks fall even when gasoline gets cheaper? Compare the price report with the short-term trend.",
        term=("Core CPI", "A measure of consumer prices that excludes food and energy to help show broader price trends."),
        story=(
            "The next day the S&P 500 edged up 0.3%. A week later the Fed raised rates 0.75 points again, and stocks made new lows at the end of the month. "
            "A cooler report in November triggered a strong rally."
        ),
        mechanism=(
            "Markets move on the difference between data and expectations. A report slightly worse than expected, especially on the core measure, can change the whole forecast for central bank policy."
        ),
        aftermath=(
            "Inflation eased through 2023 without the deep recession that many feared. The episode taught investors to watch the core measure, monthly changes and the composition of inflation."
        ),
        lesson="Look at the surprise, not the headline. A favourable headline can hide an unfavourable core.",
        quiz=("Headline CPI rose 0.1% but core CPI rose 0.6%. Which tells you more about persistent inflation?",
              ["Headline, because it includes everything.",
               "Core, because it removes volatile food and energy prices and shows underlying pressure.",
               "Neither.",
               "They always match."],
              1,
              "Core inflation strips out volatile items, so it better reveals broad price pressure that the central bank must address."),
        sources=[BLS + "cpi_09132022.htm"],
    ),
    "NM-24": dict(
        era="VII · Inflation, war and crypto winter, 2022",
        title="FTX freezes withdrawals: a crypto exchange run",
        headlines=[
            "Earlier this month a report on one trading firm’s balance sheet showed that much of its capital was tied up in the token of its sister exchange, FTX.",
            "The head of Binance, a rival exchange, said it would sell its holdings of FTX’s token. Customers rushed to pull billions of dollars from FTX within days.",
            "Today FTX halted customer withdrawals. Binance announced a non-binding agreement to acquire FTX’s international business. Bitcoin is already down about 10% on the day.",
        ],
        background=(
            "A crypto exchange holds customers’ coins and cash, like a bank holds deposits. But unlike a bank, there is no deposit insurance or central bank backstop. "
            "If customers doubt that their assets are fully backed, they all try to withdraw at once. FTX’s sister trading firm held its own exchange’s token as a major asset, which meant the value of its capital depended on confidence in FTX itself."
        ),
        bear="If the exchange cannot meet withdrawals, forced sales and contagion across the crypto market could follow.",
        bull="A rival offering to buy FTX could stabilise confidence and the market has already fallen sharply.",
        question="In a run, does the identity of the buyer or the state of the exchange’s books matter more? What would a skeptical buyer find?",
        term=("Counterparty custody risk", "The danger that the firm holding your assets cannot return them, because it lent, lost or misused them."),
        story=(
            "The next day Binance withdrew its offer after reviewing FTX’s books, and Bitcoin fell 14.6% to $15,851. FTX filed for bankruptcy on November 11. "
            "Court filings showed customer funds had been used for trading, investments and other purposes. Its founder was convicted of fraud in 2023 and sentenced to 25 years in prison."
        ),
        mechanism=(
            "Customers’ money had been commingled with the trading firm’s. When a run began, the assets weren’t there. Loss of trust is sudden and self-reinforcing in any system that depends on confidence."
        ),
        aftermath=(
            "Several lenders and funds failed in the following weeks. Regulators intensified oversight of crypto firms. The rescue pattern of Lehman and LTCM did not repeat, because no central bank stood behind the sector."
        ),
        lesson="Old lessons return in new wrappers. Ask who holds your assets, whether they can be lent or reused, and what happens if everyone asks for them at once.",
        quiz=("What was the core failure at FTX?",
              ["A computer error deleted customer records.",
               "Customer assets were used for other purposes, so the exchange could not repay everyone who asked.",
               "Bitcoin itself stopped working.",
               "Trading volume was too low."],
              1,
              "Customer deposits were commingled with and spent by an affiliated trading firm, leaving a large hole when withdrawals were demanded."),
        sources=[WIKI + "Bankruptcy_of_FTX"],
    ),
    "NM-25": dict(
        era="VIII · Fragility and policy shocks, 2023–2025",
        title="Silicon Valley Bank and Signature Bank fail",
        headlines=[
            "Authorities closed Silicon Valley Bank on Friday and Signature Bank on Sunday. Regulators said all depositors, including those above the insured limit, will have full access to their money.",
            "The Federal Reserve created a new lending programme for banks, valuing certain collateral at face value. Officials said shareholders and some creditors of the failed banks would receive no protection.",
            "Shares of other regional banks fell sharply on Monday, and the 2-year Treasury yield had its biggest three-day drop in decades.",
        ],
        background=(
            "SVB took in huge deposits during the tech boom and invested many of them in long-term bonds. When the Fed raised rates, those bonds lost value. "
            "Almost all its deposits exceeded the insured limit, so customers had a reason to leave at the first sign of trouble. Social media and mobile banking let them do so in hours, and SVB lost $42 billion in a single day."
        ),
        bear="Depositors at other banks might move their money too, forcing those banks to raise cash by selling bonds at a loss.",
        bull="Protecting deposits could reduce panic and limit further withdrawals.",
        question="Do yields and volatility suggest investors sought safety? What evidence would indicate that protections helped calm them?",
        term=("Bank run", "Many customers try to withdraw money from the same bank at once, which can sink even a bank that was healthy before."),
        story=(
            "The S&P 500 rose 1.7% the next day. But the stress continued: Credit Suisse needed support and First Republic was rescued by a group of banks, before failing in May and being sold to JPMorgan."
        ),
        mechanism=(
            "A bank earns money by lending long and borrowing short. When interest rates rise fast, long-term assets lose value, and if depositors flee, the bank must realise the loss. "
            "Insurance and central bank lending are the tools that stop a run from becoming a spiral."
        ),
        aftermath=(
            "The Fed raised rates again two weeks later, and the banking system stabilised with support. Regulators reviewed their oversight of mid-sized banks and the speed of digital bank runs."
        ),
        lesson="Rising interest rates make bond prices fall. The danger is not the loss on paper but the possibility of being forced to realise it. Confidence is a bank’s most important asset.",
        quiz=("Why did SVB’s bonds lose value when interest rates rose?",
              ["Because bond prices fall when yields rise.",
               "Because bonds became illegal.",
               "Because the bonds were issued by Silicon Valley.",
               "Because inflation fell."],
              0,
              "A bond paying a fixed coupon becomes less attractive when new bonds pay more, so its price falls."),
        sources=[FED + "monetary20230312b.htm", FRB + "silicon-valley-bank-failure"],
    ),
    "NM-26": dict(
        era="VIII · Fragility and policy shocks, 2023–2025",
        title="The August 2024 global sell-off and the yen carry trade",
        headlines=[
            "The July jobs report showed 114,000 payroll gains and an unemployment rate that rose to 4.3%. The two prior months were revised down by 29,000.",
            "The Bank of Japan raised rates and the yen jumped sharply against the dollar. On Monday Japan’s Nikkei fell 12%, its worst day since 1987.",
            "The VIX spiked above 60 during trading before closing near 38. Berkshire Hathaway disclosed that it cut its Apple stake.",
        ],
        background=(
            "For years Japanese interest rates were close to zero, so investors borrowed yen cheaply to buy higher-yielding assets elsewhere. That is the carry trade. "
            "If the yen rises, the debt becomes more expensive in dollar terms, and traders rush to sell assets and repay. Weak US jobs data made it look like the Fed was behind the curve."
        ),
        bear="A weakening jobs market can mean slower spending and lower profits, while unwinding trades can force more selling.",
        bull="Weaker hiring can also make lower interest rates more likely, and extreme VIX readings often come near short-term lows.",
        question="Compare the growing uncertainty with the stock move. How could slower hiring hurt earnings while supporting expectations for a rate cut?",
        term=("Carry trade", "Borrowing in a low-interest currency to invest in higher-yielding assets. It earns steady income until the funding currency rises."),
        story=(
            "The next day the S&P 500 rose 1.0% and Japan’s Nikkei jumped about 10%, its biggest daily gain since 2008, as the panic eased. A day later a senior Bank of Japan official said the bank would not raise rates while markets were unstable, and the VIX fell back. "
            "The S&P 500 had recovered all its losses within a few weeks."
        ),
        mechanism=(
            "When a funding trade unwinds, everyone sells at once. Once positions are cleared and policy signals calm, the selling stops and prices can bounce as quickly as they fell."
        ),
        aftermath=(
            "The Fed began cutting rates in September. The episode shows how currency moves can transmit shocks across asset classes."
        ),
        lesson="Look at funding conditions: leverage built on cheap borrowing creates sensitivity to exchange rates and rates. Panic can be shorter than the move it creates.",
        quiz=("In a carry trade, what hurts the investor?",
              ["The funding currency strengthening.",
               "The funding currency weakening.",
               "A lower tax rate.",
               "Higher company profits."],
              0,
              "If the borrowed currency strengthens, the debt is more expensive to repay, forcing investors to sell assets."),
        sources=[BLS + "empsit_08022024.htm"],
    ),
    "NM-27": dict(
        era="VIII · Fragility and policy shocks, 2023–2025",
        title="The Fed’s September 2024 half-point rate cut",
        headlines=[
            "The central bank lowered its target rate by half a percentage point to 4.75–5.00%, its first cut in more than four years.",
            "Officials cited progress on inflation and said job gains had slowed. Their projections pointed to further cuts this year and next.",
            "The S&P 500 closed at a new record high a day after the decision, up 1.7%.",
        ],
        background=(
            "A rate cut can mean two very different things. If the economy is strong and inflation is falling, a cut is like loosening a belt, a soft landing. "
            "If the economy is weakening quickly, a cut is a rescue. Investors want to know which it is. The 0.5 point size was larger than the usual 0.25 step, so it also raised the question of urgency."
        ),
        bear="A large cut could reflect concern about weakening employment, and the market is at a record.",
        bull="Lower borrowing costs may support spending and company valuations.",
        question="Compare the policy-rate clue with the 10-year yield. Why might they move differently?",
        term=("Basis point", "One hundredth of a percentage point. A half-point cut equals 50 basis points."),
        story=(
            "The following day the S&P 500 slipped 0.2% on a quarterly options expiry. In the weeks after the cut the 10-year yield climbed from about 3.7% to roughly 4.6% by year-end as the market reassessed growth and inflation, "
            "even as the Fed lowered short-term rates."
        ),
        mechanism=(
            "A central bank controls the overnight rate. Longer yields depend on expectations of future rates, inflation and the supply of bonds. They can rise even when the central bank is cutting."
        ),
        aftermath=(
            "The Fed continued cutting into December before pausing as inflation proved sticky. Mortgage rates did not fall as many hoped."
        ),
        lesson="Central banks steer short rates, not all rates. A cut after a rally can already be priced in.",
        quiz=("After the Fed cut rates, long-term yields rose. Why might that happen?",
              ["Long-term yields reflect expected growth, inflation and bond supply, not just the current policy rate.",
               "The Fed sets all rates directly.",
               "Cuts always raise yields.",
               "Yields are random."],
              0,
              "The 10-year yield embeds expectations about the entire path of rates and risk premiums, not just today’s policy setting."),
        sources=[FED + "monetary20240918a.htm"],
    ),
    "NM-28": dict(
        era="VIII · Fragility and policy shocks, 2023–2025",
        title="The tariff deadline and the largest rebound since 2008",
        headlines=[
            "New country-specific tariffs, including a combined 104% on Chinese goods, are scheduled to take effect at 12:01 a.m. Wednesday. The S&P 500 has lost about 19% from its February record in a few weeks.",
            "The VIX closed at 52, a level last seen in the 2020 and 2008 crises. Treasury market swings have been unusually large, with yields rising even as stocks fall.",
            "Officials say dozens of countries have asked to negotiate. The administration says it is open to deals but has not changed the schedule.",
        ],
        background=(
            "Tariffs are taxes on imports. Large, sudden ones can raise prices, disrupt supply chains and cut profits, and they add uncertainty because the rules can change by announcement. "
            "Stocks fell for several days. A VIX of 52 means options traders expect average daily moves of about 3.3% (52 divided by the square root of 252 trading days)."
        ),
        bear="If the deadline passes with no deal, tariffs rise sharply and the sell-off could resume.",
        bull="Investors expect negotiation. After one of the sharpest falls ever, positions are very defensive, so any hint of relief could bring a violent rebound.",
        question="With the VIX above 50, how large a move would you consider normal, and how does that change the best forecast?",
        term=("Implied volatility", "The expected size of price swings that is built into option prices. The VIX is a market-wide measure of it for the S&P 500."),
        story=(
            "In the early afternoon the President announced a 90-day pause on most of the new tariffs, though not on China, which faced rates of 125%. "
            "The S&P 500 jumped 9.5% in a single day, its best since 2008, and the Nasdaq gained more than 12%. Treasury yields spiked and the market remained very volatile for days. "
            "The S&P 500 set a new high within about two and a half months."
        ),
        mechanism=(
            "When investors are heavily hedged and policy uncertainty is the main risk, a credible hint of relief can trigger a short squeeze: everyone who sold in fear buys back at once. "
            "The best days often come in the middle of the worst periods."
        ),
        aftermath=(
            "Trade negotiations continued through 2025. The episode showed how policy announcements can affect markets as much as economic data."
        ),
        lesson="Extreme fear often sits close to extreme opportunity, but nobody knows the timing. Missing a handful of the best days in a market can dramatically reduce long-term returns, and they cluster near the worst days.",
        quiz=("The VIX is 52. Roughly how big is a typical daily move implied by that level?",
              ["About 0.5%", "About 1%", "About 3.3%", "About 52%"],
              2,
              "VIX is an annualised percentage. Divide by the square root of the roughly 252 trading days in a year: 52 / 15.9 ≈ 3.3% per day."),
        sources=[WIKI + "Liberation_Day_tariffs"],
    ),
}
