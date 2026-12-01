"""Case files 1-13: 1971-2011. Each case is blind until the forecast is locked.

Fields
  era, title            chapter label and the real event name (shown after the forecast)
  headlines             what was publicly known before the forecast session
  background            plain-language context for beginners
  bear / bull           the two opposing readings of the news
  question              an investigation prompt (also used as a hint)
  term                  (name, definition) shown in the beginner notes
  story, mechanism,     post-reveal debrief: what happened, why prices moved,
  aftermath, lesson     what came next and the transferable takeaway
  quiz                  (question, options, correct index, explanation)
  sources               primary or reference links shown after the reveal
"""

FRB = "https://www.federalreservehistory.org/essays/"
WIKI = "https://en.wikipedia.org/wiki/"

CASES_A = {
    "NM-01": dict(
        era="I · The gold anchor lifts, 1971–1985",
        title="The Nixon Shock: the dollar is cut loose from gold",
        headlines=[
            "Consumer prices are rising about 4% a year and unemployment is near 6%, a combination officials call unusually stubborn.",
            "Foreign governments hold far more dollars than the US has gold to exchange for them at the official $35 an ounce, and some have been asking for their gold.",
            "On Sunday evening the President announced a 90-day freeze on wages and prices, a 10% surcharge on imports, and that the US would stop exchanging dollars for gold. The stock market was closed when this was said.",
        ],
        background=(
            "After the Second World War, the Bretton Woods system tied the world’s currencies to the US dollar, and the dollar to gold at $35 an ounce. "
            "That worked while the US held plenty of gold. But years of spending on the Vietnam War and domestic programmes put more dollars into the world than the US could back with gold. "
            "Other governments began to suspect they would be left holding dollars worth less than promised, so they asked for gold instead. "
            "On top of that, prices were rising faster each year. This weekend the US responded with several big moves at once, and investors will see them for the first time on Monday morning."
        ),
        bear="A 10% tax on imports could provoke other countries to hit back, hurting trade and sales. Ending the dollar’s link to gold leaves no one sure what the dollar is worth.",
        bull="Wage and price controls promise to cool inflation, which squeezes company profits. A cheaper dollar could help US exporters.",
        question="One surprise lowers a worry (inflation) while raising another (trade war and a weaker dollar). Which one would a stock trader weigh first on the Monday after?",
        term=("Fiat money", "Money that has value because a government declares it legal tender and people trust it, not because it can be swapped for gold or another commodity. Today’s dollar, euro and yen are all fiat currencies."),
        story=(
            "The market opened to one of its best days in years. The Dow Jones average jumped about 4% on record trading volume, and the Nasdaq Composite in this data rose 2.3%. "
            "Investors focused on the part of the package they could value immediately: a promise to hold down prices and wages."
        ),
        mechanism=(
            "Inflation squeezes profits because a company’s costs rise before it can raise its own prices. A freeze looked like a quick fix for that. "
            "The longer-term question, what money is worth when nothing backs it, is hard to price on a Monday morning, so the short-term good news won the first round."
        ),
        aftermath=(
            "The price controls were gradually abandoned and inflation returned stronger, reaching double digits after the 1973 oil shock. The currencies of the world began to float against one another, "
            "creating today’s foreign exchange market. Gold, no longer capped at $35, rose to about $850 by 1980."
        ),
        lesson="A single announcement can contain good and bad news. Markets price the part they can measure fastest. A first-day reaction is not a verdict on the long-run consequences.",
        quiz=("What did “closing the gold window” change?",
              ["Banks were no longer allowed to lend gold to customers.",
               "Foreign governments could no longer swap dollars for US gold at a fixed price.",
               "The US switched to a silver standard.",
               "Private citizens were banned from owning gold."],
              1,
              "Closing the gold window ended dollar convertibility for foreign central banks. That turned the dollar into pure fiat money and set currencies free to float."),
        sources=[FRB + "gold-convertibility-ends", "https://history.state.gov/milestones/1969-1976/nixon-shock"],
    ),
    "NM-02": dict(
        era="I · The gold anchor lifts, 1971–1985",
        title="The Volcker shift: the Fed changes how it fights inflation",
        headlines=[
            "Consumer prices are up nearly 12% from a year earlier, among the highest rates in peacetime US history.",
            "The dollar has been weak, gold has surged to record highs, and the new Fed chairman, in office since August, cut short a trip abroad to return home.",
            "On Saturday the Federal Reserve held an unscheduled meeting. It raised the discount rate to 12% and said it would steer by the growth of bank reserves, letting interest rates move wherever that required.",
        ],
        background=(
            "Through the 1970s inflation climbed in successive waves, and people began to expect it to continue, which pushed wages and prices up even further. "
            "Until now the Fed tried to control inflation by choosing a target interest rate and adjusting the money supply to match. That approach had repeatedly failed to stop prices rising. "
            "The new approach is blunter. If the Fed holds back the supply of reserves, interest rates are free to rise as high as needed to slow borrowing and spending. "
            "It is the central bank signalling that it will accept pain to break inflation."
        ),
        bear="Much higher borrowing costs squeeze companies and consumers who borrow, and could push the economy into recession.",
        bull="A credible fight against inflation protects the long-run value of money and profits, and ends the uncertainty about what prices will do.",
        question="Look at the size of the last session’s move compared with a normal day. Would you expect a historic policy shift to produce a historic one-day reaction?",
        term=("Discount rate", "The interest rate the central bank charges commercial banks for short-term loans. Raising it signals tighter money and makes borrowing more expensive across the economy."),
        story=(
            "Stocks barely reacted. The Nasdaq Composite slipped under 1%. The real shock was in bonds and interest rates, where prices fell sharply and yields leapt. "
            "Over the next year and a half the federal funds rate climbed from about 11.5% to above 20% in 1981, and unemployment rose above 10%."
        ),
        mechanism=(
            "Stock prices reflect expected future profits and the rate used to discount them. A rate shock takes time to filter into borrowing, spending and earnings. "
            "On day one traders knew the direction but not the size of the damage, so equities drifted rather than crashed."
        ),
        aftermath=(
            "The policy broke the back of inflation, which fell from about 13% in 1980 to under 4% by 1983, but at the cost of the deepest recession since the 1930s. "
            "It is the foundational episode behind the idea that central banks must be credible about controlling inflation."
        ),
        lesson="Historic events do not always cause dramatic one-day moves. When a policy works through borrowing costs, the market reaction can be spread over months.",
        quiz=("When the Fed decided to steer by the money supply instead of the interest rate, what became more likely?",
              ["Interest rates would be fixed at 12%.",
               "Interest rates could swing higher, and more volatile, than before.",
               "Banks would stop lending.",
               "The dollar would be tied to gold again."],
              1,
              "By controlling the quantity of reserves rather than the price of borrowing, the Fed let interest rates rise as far as the market required."),
        sources=[FRB + "volcker-disinflation", FRB + "great-inflation"],
    ),
    "NM-03": dict(
        era="I · The gold anchor lifts, 1971–1985",
        title="The Plaza Accord: governments agree to weaken the dollar",
        headlines=[
            "The dollar has surged for five years, hurting US manufacturers and widening the trade deficit. Congress is weighing tariffs.",
            "Finance ministers and central bank governors of the US, Japan, West Germany, France and Britain met on Sunday at New York’s Plaza Hotel.",
            "Their statement said some further orderly appreciation of the main non-dollar currencies against the dollar is desirable, and that they stand ready to cooperate to encourage it.",
        ],
        background=(
            "A currency’s value shows up as an exchange rate. This case is quoted in yen per US dollar: when the number falls, the yen is getting stronger and the dollar weaker. "
            "In the early 1980s high US interest rates attracted money from abroad and pushed the dollar to extremes. American exports became expensive and imports cheap. "
            "Instead of letting the market sort it out, five major governments met in public and said they wanted the dollar lower."
        ),
        bear="Watch the number: when governments tell traders they want the dollar lower and promise to act, it may push the yen per dollar down sharply.",
        bull="The dollar already slipped on Friday, and some traders may expect governments to lose interest, so the number could bounce back.",
        question="Governments can sell dollars in unlimited amounts if they choose. Why does an announcement from five of them together matter more than one acting alone?",
        term=("Exchange rate intervention", "When a government or central bank buys or sells a currency in the market to push its price in a chosen direction."),
        story=(
            "On Monday the dollar dropped about 3.4% against the yen, the biggest one-day fall the dollar had seen in years. The yen rose from 240 to roughly 232 per dollar. "
            "By the end of 1987 it stood around 120."
        ),
        mechanism=(
            "Traders do not need to wait for intervention to occur; the credible promise to act is itself the trade. Coordination removed the usual risk that one government would be fighting the market alone."
        ),
        aftermath=(
            "A much stronger yen hurt Japanese exporters, and the Bank of Japan responded with very low interest rates. Cheap credit then helped feed the asset bubble you will meet in a later case. "
            "In 1987 the Louvre Accord tried to stabilise currencies the other way once the dollar had fallen far enough."
        ),
        lesson="Credibility moves currencies. Coordinated, public commitments are more powerful than quiet interventions. Also, quote conventions matter: a lower yen-per-dollar number means a stronger yen.",
        quiz=("The yen moves from 240 to 232 per dollar. What happened?",
              ["The yen weakened.", "The yen strengthened.", "The dollar strengthened.", "Nothing, since the change is small."],
              1,
              "It now takes fewer yen to buy a dollar, so each yen is worth more. The yen strengthened and the dollar weakened."),
        sources=[FRB + "plaza-and-louvre-accords"],
    ),
    "NM-04": dict(
        era="II · Crashes, bubbles and broken pegs, 1987–1998",
        title="Black Monday: the largest one-day crash in US history",
        headlines=[
            "The Dow Jones Industrial Average fell about 22.6% in one session, the biggest one-day percentage fall on record. Overseas markets had fallen sharply earlier.",
            "Trading volume overwhelmed exchange systems. Brokers and market makers could not be reached by phone, and some stocks stopped trading.",
            "Before Tuesday’s open, the Federal Reserve said it stood ready to serve as a source of liquidity to support the economic and financial system.",
        ],
        background=(
            "Stocks had risen steeply for five years. Some big investors had bought portfolio insurance, a strategy that automatically sells index futures as prices fall to limit losses. "
            "It worked only if someone was always willing to buy. When many investors followed the same rule at once, selling beget more selling. "
            "The Nasdaq market works through dealers who quote prices by telephone. If they step back, it becomes difficult to sell anything at any price."
        ),
        bear="Forced sellers still need to get out, and dealers may refuse to take on more shares. A fall can feed on itself.",
        bull="After a 10%+ plunge, prices may overshoot to the downside. The Fed’s statement and cheaper valuations could bring buyers back.",
        question="Dealers on Nasdaq must stand ready to buy from sellers. What happens to prices if they stop answering the phone?",
        term=("Market liquidity", "How easily you can trade without moving the price much. In a crisis liquidity can vanish exactly when people most want to sell."),
        story=(
            "The Dow bounced and finished Tuesday up about 6%. The Nasdaq Composite did the opposite and fell another 9.0% in this data. The same shock hit two markets differently."
        ),
        mechanism=(
            "On Nasdaq, many dealers stopped answering calls or refused to trade, so sellers found no bids. On the NYSE, where specialist firms and the Fed’s promise of liquidity restored some order, buyers returned. "
            "Market structure, who is obliged to buy, determined who could exit."
        ),
        aftermath=(
            "The Fed’s quick liquidity support helped avoid a wider financial and economic crisis. The US economy kept growing. Exchanges later introduced circuit breakers, which pause trading after steep falls, "
            "and portfolio insurance faded from use."
        ),
        lesson="Prices can overshoot, and the plumbing of a market matters as much as the news. A rebound in one market does not mean all markets recovered.",
        quiz=("Why could the Nasdaq keep falling the day after Black Monday while the Dow rebounded?",
              ["Nasdaq companies had worse earnings that week.",
               "Many Nasdaq dealers stopped quoting prices, leaving sellers with no buyers.",
               "The Nasdaq was closed.",
               "Nasdaq companies were not affected by the Fed."],
              1,
              "Nasdaq trading depended on dealers who stepped back. Liquidity, not just opinions about value, determines what price you can get."),
        sources=[FRB + "stock-market-crash-of-1987"],
    ),
    "NM-05": dict(
        era="II · Crashes, bubbles and broken pegs, 1987–1998",
        title="Japan’s bubble cracks: the Nikkei’s first big break",
        headlines=[
            "The Nikkei 225 has fallen about 28% from its record close of roughly 38,900 in December 1989.",
            "The Bank of Japan has raised its key interest rate several times since mid-1989, most recently to 5.25% in March 1990.",
            "Beginning April 1, Japan’s Ministry of Finance told banks to limit the growth of their real estate lending.",
        ],
        background=(
            "After the Plaza Accord strengthened the yen, Japan cut interest rates to protect exporters. Cheap loans went into land and shares. Land prices rose so high that "
            "banks were willing to lend more against property whose value kept rising, which pushed prices up further. At the peak, Japanese shares traded at more than 60 times earnings. "
            "Then the central bank started raising rates to stop the boom, and regulators clamped down on property loans."
        ),
        bear="Credit tightening on property can start a loop: lower prices reduce collateral, which reduces lending, which lowers prices again.",
        bull="After a 6.6% one-day plunge the market may be oversold, and bargain hunters or institutions defending prices could lift it.",
        question="Compare the latest move with the usual daily swing in the window. What does a very large down day tell you about how nervous holders already are?",
        term=("Asset bubble", "A period when prices rise far beyond what the underlying earnings or rents could justify, driven by the expectation that prices will keep rising."),
        story=(
            "After a 6.6% drop the Nikkei bounced 2.7% the next day. But this was only the first break. Within two years it had lost more than half its value, and it eventually fell to about 7,000 in 2009."
        ),
        mechanism=(
            "Banks had loaned heavily against property and shares. As prices fell, collateral lost value and banks were left with bad loans they were slow to recognise. "
            "Borrowers repaid debts rather than invest. Growth slowed for years in what is often called Japan’s lost decades."
        ),
        aftermath=(
            "The Nikkei did not regain its 1989 peak until February 2024, thirty-four years later. The episode shaped central banks’ thinking about the risks of letting asset bubbles build and about the danger of deflation."
        ),
        lesson="Bubbles rarely deflate in a straight line: sharp rebounds are common inside a long decline. Loans backed by inflated assets turn a market fall into an economic problem.",
        quiz=("Why can the collapse of an asset bubble hurt the wider economy?",
              ["Because investors lose interest in shopping.",
               "Because the loans that financed the boom are secured by assets that now fall in value, weakening banks and cutting lending.",
               "Because governments always raise taxes.",
               "Because bubbles only affect stock exchanges."],
              1,
              "The link is credit. When collateral value falls, banks lose capital and lend less, which slows spending and further reduces prices."),
        sources=[WIKI + "Japanese_asset_price_bubble"],
    ),
    "NM-06": dict(
        era="II · Crashes, bubbles and broken pegs, 1987–1998",
        title="Black Wednesday: Britain is forced out of the ERM",
        headlines=[
            "Italy devalued the lira at the weekend. Traders are asking which currency in the European Exchange Rate Mechanism is next.",
            "Sterling is trading at the bottom of its permitted band against the German mark, and the Bank of England is buying pounds to hold it up.",
            "Ministers repeat that the government will not devalue and will stay in the mechanism. Germany’s central bank shows no sign of cutting its interest rates.",
        ],
        background=(
            "In 1990 Britain joined the ERM, which promised to keep the pound within a narrow band against the German mark. To do that, Britain had to match German interest rates or buy pounds with its reserves. "
            "But Germany was keeping rates high after reunification, while Britain was in recession and families were struggling with expensive mortgages. "
            "A fixed rate is a promise, and speculators can bet that the promise will break. If it holds they lose little; if it breaks they earn a fortune."
        ),
        bear="Keep an eye on the dollar-per-pound number: if the peg breaks, the pound could fall hard, and the number with it.",
        bull="The Bank of England has big reserves, can raise interest rates sharply, and the government says it is committed. The number could hold or even recover.",
        question="A government that raises interest rates to 15% to defend its currency hurts its own households. How long will traders believe it will keep doing so?",
        term=("Currency peg", "A policy of keeping an exchange rate fixed or within a narrow band. It needs reserves and credibility to survive."),
        story=(
            "On Wednesday, September 16, the Bank of England raised rates from 10% to 12% in the morning and promised 15% later in the day. Nobody believed it would last. "
            "By midday in New York the pound was down about 3%, and that evening Britain left the mechanism. The pound kept falling in the following weeks. Speculators including George Soros were reported to have made around a billion dollars."
        ),
        mechanism=(
            "A speculator who sells a currency short risks little when a government is already at the edge of its limits. Traders sold pounds, the Bank bought them, and reserves drained. "
            "Even enormous rate hikes could not convince the market that the pain was sustainable."
        ),
        aftermath=(
            "Britain cut interest rates after leaving the ERM, and the economy recovered more quickly than many expected. The episode helped lead the UK to keep its own currency and eventually stay out of the euro."
        ),
        lesson="A currency peg is a political promise as much as a financial one. Markets test it by asking how much pain a government will tolerate to defend it.",
        quiz=("Why did a rate rise to 15% fail to save the pound?",
              ["The rate rise was illegal.",
               "Traders did not believe a recession-hit government would sustain such punishing rates.",
               "Interest rates do not affect currencies.",
               "The German mark was falling."],
              1,
              "Credibility is about willingness as well as ability. If investors think a defence will be abandoned, they sell before it is."),
        sources=[WIKI + "Black_Wednesday"],
    ),
    "NM-07": dict(
        era="II · Crashes, bubbles and broken pegs, 1987–1998",
        title="The baht breaks: the start of the Asian financial crisis",
        headlines=[
            "Thailand has kept the baht in a narrow range against a basket dominated by the US dollar for more than a decade.",
            "Exports have slowed, the current account deficit is around 8% of GDP, and several property developers and finance companies are in trouble.",
            "The central bank has used large amounts of its foreign currency reserves defending the baht, much of it through forward contracts that are not obvious in the headline figures.",
        ],
        background=(
            "Thai companies and banks had borrowed heavily in US dollars because dollar interest rates were lower than baht rates, and the fixed exchange rate made it seem safe. "
            "That money funded property and factories. As exports slowed, investors began to worry the baht was overvalued, and the central bank spent reserves to defend it. "
            "This case is quoted in baht per dollar, so a higher number means a weaker baht."
        ),
        bear="Looking at baht per dollar, a currency collapse would push the number sharply higher.",
        bull="The central bank has promised to defend the baht and has capital controls in reserve. The number may stay near its long-held level.",
        question="The currency has barely moved for years. Is that evidence it is safe, or evidence that something is holding it in place?",
        term=("Foreign currency debt", "A loan owed in another country’s currency. If your own currency falls, the amount you owe rises in your local money."),
        story=(
            "On July 2 the central bank let the baht float. In New York it fell about 19% in a single day, which is a 23% rise in baht per dollar in this data. "
            "By January 1998 it had reached 56 per dollar, more than double the pre-float level."
        ),
        mechanism=(
            "Once the peg broke, companies with dollar loans suddenly owed far more in baht while their revenue stayed in baht. Many became insolvent. "
            "Foreign lenders pulled back from neighbouring countries with similar weaknesses."
        ),
        aftermath=(
            "The crisis spread to Indonesia, Malaysia, the Philippines and South Korea. The IMF organised rescue loans with strict conditions. "
            "Many Asian countries rebuilt their foreign currency reserves afterwards to avoid a repeat."
        ),
        lesson="A calm price can hide risk building underneath it. Mismatches between the currency you earn and the currency you owe are a classic source of crises.",
        quiz=("Why did the falling baht make Thai companies’ problems worse?",
              ["Many had borrowed in US dollars, so the baht cost of repaying rose sharply.",
               "Their customers all left Thailand.",
               "Thai interest rates fell.",
               "The IMF had forbidden them to repay."],
              0,
              "A currency mismatch means revenue arrives in one currency while debts are due in another. When the debt currency strengthens, repayment suddenly costs more."),
        sources=[FRB + "asian-financial-crisis"],
    ),
    "NM-08": dict(
        era="II · Crashes, bubbles and broken pegs, 1987–1998",
        title="Long-Term Capital Management: the hedge fund that threatened Wall Street",
        headlines=[
            "Russia defaulted on its domestic debt and devalued the rouble in August, sending investors rushing toward safer assets such as US Treasuries.",
            "Long-Term Capital Management, a hedge fund run by finance veterans and Nobel prize-winning academics, told investors it had lost nearly half of its capital in August.",
            "Reports say the fund’s lenders have been pressing it for more cash and that a group of firms has made an offer for its portfolio. Federal Reserve officials are watching.",
        ],
        background=(
            "LTCM bet that prices of similar bonds would converge: if one cost slightly more than its twin, it would sell the expensive one and buy the cheap one, earning a small gain when they met. "
            "To make small gains worthwhile it borrowed enormous sums, owning over $100 billion of assets with less than $5 billion of its own capital. "
            "When the Russian default sent investors to safety, the gaps between safe and risky bonds widened instead of narrowing, and the fund’s losses grew."
        ),
        bear="If the fund must sell to meet demands, it will push prices down on the same holdings that other firms own, spreading the damage.",
        bull="An organised rescue or a central bank rate cut could calm markets and stop forced selling.",
        question="If a fund has to sell assets that many other investors also own, who ends up paying for its losses?",
        term=("Leverage", "Borrowing to take a bigger position. It magnifies gains and losses relative to your own money."),
        story=(
            "The next day the Nasdaq fell 2.3%. That evening the New York Fed gathered the heads of major Wall Street banks, and they agreed on a $3.6 billion rescue of LTCM. "
            "The Fed cut interest rates three times in the following weeks."
        ),
        mechanism=(
            "A leveraged fund cannot wait for its bets to turn profitable. When prices move against it, lenders demand cash and it has to sell, which pushes prices further against it. "
            "The firms that lent to LTCM also feared losses, so credit tightened across the market."
        ),
        aftermath=(
            "Markets stabilised within weeks. The rescue raised questions about whether the government’s involvement encouraged risk-taking, a problem called moral hazard. "
            "The lessons about leverage and connections were largely forgotten before 2008."
        ),
        lesson="A strategy can be right in the long run and still bankrupt you if you run out of money before it works. Leverage reduces your ability to wait.",
        quiz=("A fund owns $100 of assets using $4 of its own money and $96 of borrowing. If the assets fall 4%, what happens?",
              ["It loses 4% of its own money.",
               "It loses all of its own money.",
               "Nothing, if it holds on.",
               "It gains money because the debt is smaller."],
              1,
              "A 4% fall in $100 is $4. That equals all of the fund’s own capital. With 25-to-1 leverage, a small price move can erase equity entirely."),
        sources=[FRB + "ltcm-near-failure"],
    ),
    "NM-09": dict(
        era="III · Bubble and shock, 2000–2001",
        title="The dot-com crash: the Nasdaq’s record drop",
        headlines=[
            "The Nasdaq Composite is about a third below its March record of roughly 5,050 and is on track for its worst week on record.",
            "March consumer prices rose 0.7%, more than expected, raising worry that the Fed will keep raising interest rates. It has already done so several times since last summer.",
            "A federal judge recently found that Microsoft broke antitrust law. The weekend deadline to file US income taxes is approaching, and some investors are selling shares to pay tax on their gains.",
        ],
        background=(
            "In the late 1990s the internet looked like it would transform business. Investors paid enormous prices for companies with little or no profit, and sometimes little revenue, on the belief that they would grow into their valuations. "
            "A stock’s price reflects the cash it is expected to earn over many years. When interest rates rise, those far-off profits are worth less today, and growth stocks suffer most."
        ),
        bear="If prices were based on hopes that now look less realistic, valuations can fall much further.",
        bull="After one of the biggest one-day declines on record, buyers may step in, and traders who sold for tax reasons might return.",
        question="Compare the latest one-day move with the 20-session trend. Can a market drop 10% in one day and still rise on the next?",
        term=("Valuation", "An estimate of what an asset is worth given expected future cash flows and risk."),
        story=(
            "Friday’s 9.7% fall was the Nasdaq’s largest drop in points at the time. Monday the market bounced 6.6% in this data. But it was a pause in a long decline: "
            "the index bottomed at 1,114 in October 2002, down 78% from its peak."
        ),
        mechanism=(
            "The market had priced in years of rapid profit growth. When rates rose and the first companies disappointed, investors reassessed the profits they expected. "
            "Many firms burned through cash and went bankrupt, which tested the belief that growth alone justified any price."
        ),
        aftermath=(
            "The Nasdaq did not return to its March 2000 level until 2015. Technology still changed the world, but investors who paid extreme prices waited fifteen years just to break even."
        ),
        lesson="A great technology can be a poor investment if you pay too much for it. Sharp rallies inside a falling market are common and do not by themselves signal the end of the decline.",
        quiz=("The Nasdaq fell 78% from peak to trough. What gain was needed to return to the peak?",
              ["78%", "100%", "About 355%", "About 22%"],
              2,
              "If the index falls to 22% of its peak, you need it to multiply by 1/0.22 ≈ 4.55, a gain of about 355%. Big losses are asymmetric."),
        sources=[FRB + "dot-com-bubble", "https://fred.stlouisfed.org/series/NASDAQCOM"],
    ),
    "NM-10": dict(
        era="III · Bubble and shock, 2000–2001",
        title="September 11: the market reopens after a four-day closure",
        headlines=[
            "US stock exchanges have been closed since the September 11 terror attacks, the longest shutdown since 1933.",
            "Airlines have been grounded for days, insurers face huge claims, and many Wall Street firms lost offices and communications near the World Trade Center site.",
            "Before the open on Monday, the Federal Reserve cut its target for the federal funds rate by half a percentage point to 3.00%, after stating that it was open and ready to provide liquidity.",
        ],
        background=(
            "The economy was already weak after the dot-com bust. The attacks added shock and uncertainty on top of that. The decision date here is the last close before the attacks. "
            "Because trading was shut, every buy and sell order that built up over four days would hit the market at once on the reopening. "
            "Central banks worked behind the scenes to keep payments flowing and cash available, which is vital when confidence breaks."
        ),
        bear="Four days of fear, no way to sell, and an airline and insurance industry in crisis suggest a very large drop on the first day.",
        bull="The rate cut, a nation’s determination to carry on, and stocks that were already cheaper than a year ago may limit the damage.",
        question="After a long closure the market has to do all of its adjusting in one session. How would that change the size of a normal-looking reaction?",
        term=("Circuit breaker", "A rule that pauses trading when prices fall too far, too fast, to give people time to think. Many were introduced after the 1987 crash."),
        story=(
            "The Nasdaq fell 6.8% in this data and the Dow lost about 684 points, its largest one-day point drop to that time. Airline shares fell by a third or more. "
            "Within a few weeks, though, the S&P 500 recovered much of its loss."
        ),
        mechanism=(
            "The first session reflects accumulated fear, forced selling, and genuine economic damage. Over time, policy action and the passage of the initial shock let prices recover, even though the bear market from the dot-com bust continued."
        ),
        aftermath=(
            "The S&P 500 returned to its pre-attack level by November, but the deeper bear market continued into 2002. Insurance, airline security and corporate risk practices changed permanently."
        ),
        lesson="Markets absorb shock and policy response quickly. Trading halts do not stop the information from arriving, it just means the price must adjust in one go.",
        quiz=("After a multi-day closure, why can the first session see a very large move?",
              ["Because fewer people trade.",
               "Because information and selling pressure built up while nobody could trade, and the price must adjust all at once.",
               "Because the exchanges change their rules.",
               "Because volatility is always high on Mondays."],
              1,
              "Closure does not stop news from arriving. It just delays the price adjustment until trading resumes."),
        sources=[FRB + "9-11"],
    ),
    "NM-11": dict(
        era="IV · The credit crisis and its aftershocks, 2008–2011",
        title="Lehman Brothers collapses",
        headlines=[
            "Lehman Brothers, the fourth-largest US investment bank, filed for Chapter 11 bankruptcy after talks with potential buyers failed. The US government declined to provide financial support.",
            "Bank of America agreed to buy Merrill Lynch, another major investment bank, for about $50 billion.",
            "AIG, a giant insurer that sold protection on mortgage securities, is scrambling for cash and its credit ratings are under review.",
        ],
        background=(
            "Banks had packaged home mortgages into securities and spread them around the world. When home prices fell and borrowers defaulted, nobody knew exactly which firms held the losses. "
            "Banks fund themselves by borrowing short-term. If lenders lose confidence, the money can disappear quickly. Lehman, with huge mortgage-related holdings, ran out of both capital and lenders. "
            "Letting it fail was supposed to teach discipline, but it also made every other firm ask: who is next?"
        ),
        bear="If healthy firms cannot tell who is exposed, they may stop lending to one another. Credit markets could seize up.",
        bull="Officials have shown they will arrange rescues for some firms, and a rebound from the day’s sharp fall is common.",
        question="What would happen to a bank that has to roll over its borrowing every night if lenders start to doubt it?",
        term=("Counterparty risk", "The chance that the other side of a financial deal cannot pay what it promised."),
        story=(
            "The next session, the Nasdaq rose 1.3% in this data, a small bounce. That evening the Fed announced an $85 billion rescue loan for AIG, and a large money market fund “broke the buck,” which sent panic through short-term funding."
        ),
        mechanism=(
            "The modern financial system depends on trust between institutions. Lehman’s failure suggested that no firm was safe, so lenders hoarded cash. "
            "Without credit, even healthy firms struggle to pay for everyday expenses."
        ),
        aftermath=(
            "Governments around the world guaranteed bank deposits and injected capital. The crisis led to the worst global recession since the 1930s and to reforms such as higher capital requirements for banks."
        ),
        lesson="A one-day bounce does not mean a crisis is over. When trust breaks, losses can spread through relationships that were invisible before.",
        quiz=("Why did Lehman’s failure raise borrowing costs for healthy firms?",
              ["Lenders could not tell who else was exposed and so held onto cash.",
               "The government banned lending.",
               "Home prices rose.",
               "Interest rates were fixed by law."],
              0,
              "When it is unclear who holds the losses, lenders demand higher rates or refuse to lend at all. That is counterparty risk spreading through the system."),
        sources=[FRB + "great-recession-and-its-aftermath", FRB + "global-financial-crisis"],
    ),
    "NM-12": dict(
        era="IV · The credit crisis and its aftershocks, 2008–2011",
        title="The House rejects the first financial rescue bill",
        headlines=[
            "By a vote of 228 to 205, the House of Representatives rejected a $700 billion plan to buy troubled assets from financial firms. The Dow lost nearly 780 points, its biggest one-day point drop ever.",
            "Overnight lending between banks has jumped to extreme levels, and Citigroup agreed to buy Wachovia’s banking operations with help from the FDIC.",
            "European governments are rescuing banks of their own, including Fortis and Bradford & Bingley.",
        ],
        background=(
            "After Lehman’s collapse, the Treasury asked Congress for the authority to spend $700 billion buying risky mortgage assets from banks. The idea was to remove uncertainty about their balance sheets so lending could restart. "
            "Politicians were reluctant because it looked like a bailout for Wall Street, and many voters objected. The vote was held during trading hours. As votes came in, the market fell."
        ),
        bear="A failed bill leaves banks without help, lending frozen and policy uncertain, which could deepen the sell-off.",
        bull="Leaders in both parties support a revised bill. After a 9% fall, a deal might come soon and push prices up.",
        question="Is the failed vote the end of the plan, or the start of negotiations? What does the size of the fall tell you about what the market assumed before the vote?",
        term=("Credit freeze", "Lenders sharply restrict borrowing. Even companies with viable operations can struggle to pay for everyday expenses."),
        story=(
            "The Nasdaq bounced 5.5% the next day. Congress passed a revised bill on October 3. But the crisis was not over: October 2008 became one of the worst months for stocks ever, "
            "and the market did not bottom until March 2009."
        ),
        mechanism=(
            "The market expected the bill to pass. When it did not, prices fell to reflect a no-rescue scenario. "
            "The next day brought a bounce as traders judged that lawmakers would eventually act."
        ),
        aftermath=(
            "The Treasury later used the money to inject capital directly into banks rather than buy their assets. Most of the funds were eventually repaid. The episode shaped how people think of bank bailouts."
        ),
        lesson="Markets price probabilities. A surprise against the expected outcome can cause a violent move, and a partial reversal can follow when the odds shift back.",
        quiz=("What was the original purpose of the $700 billion rescue plan?",
              ["Pay off homeowners’ mortgages.",
               "Remove uncertain assets from bank balance sheets so that lending could restart.",
               "Fund a new government bank.",
               "Reduce taxes."],
              1,
              "By taking troubled assets off bank balance sheets, the Treasury hoped to reduce uncertainty and restore confidence in lending."),
        sources=[FRB + "great-recession-and-its-aftermath", "https://clerk.house.gov/Votes/2008674"],
    ),
    "NM-13": dict(
        era="IV · The credit crisis and its aftershocks, 2008–2011",
        title="The US credit rating is cut for the first time",
        headlines=[
            "After the close on Friday, Standard & Poor’s lowered the US long-term credit rating from AAA to AA+ for the first time in history, citing doubts about budget plans after the debt-ceiling deal.",
            "Italian and Spanish government bond yields are near levels that investors fear are unsustainable, and the European Central Bank has privately urged both governments to act.",
            "The July jobs report showed 117,000 new jobs and an unemployment rate of 9.1%. US shares have fallen sharply in recent days.",
        ],
        background=(
            "The US Treasury has long been seen as the world’s safest asset, and a AAA rating is a rating agency’s opinion that a borrower will almost certainly repay. "
            "A rating cut might raise the cost at which the government borrows. But Europe was also in a debt crisis, and investors worried about slowing global growth. "
            "The decision to downgrade came on Friday evening, so no one could trade on it until Monday morning."
        ),
        bear="A downgrade may force some investors to sell Treasuries and signals trouble for the world’s largest economy, on top of a European crisis.",
        bull="Ratings are only opinions, and the market had already fallen sharply in recent days. Policymakers could step in.",
        question="Look at the yields on 10-year Treasuries. If the US is less safe, why might investors still buy its bonds?",
        term=("Credit rating", "A grade from an agency such as S&P that estimates how likely a borrower is to repay its debt. AAA is the highest."),
        story=(
            "On Monday the Nasdaq fell 6.9% in this data and the VIX jumped to 48. Yet the yield on the 10-year Treasury fell, from 2.58% to 2.40%, meaning bond prices rose. "
            "On Tuesday the Fed said it expected to keep rates near zero through mid-2013, and stocks surged."
        ),
        mechanism=(
            "When global fear rises, investors prefer assets that can be sold quickly and are backed by the deepest market. Treasuries still fit that description, and so there was no alternative. "
            "The stock market fell on fears about global growth and Europe, not mainly because of the rating itself."
        ),
        aftermath=(
            "The US kept borrowing at very low rates. Daily swings of 4% or more became common for about a week. The episode revealed how political fights over the debt ceiling can affect confidence."
        ),
        lesson="A downgrade can coexist with a rally in the downgraded asset. Relative safety matters more than absolute quality when fear is high.",
        quiz=("Why did Treasury yields fall right after the downgrade?",
              ["Investors still bought Treasuries as a place to hide, pushing prices up and yields down.",
               "The government paid off all its debt.",
               "The rating agency reversed its decision.",
               "Treasury bills were banned."],
              0,
              "Bond prices and yields move in opposite directions. Strong demand for Treasuries as a refuge pushed their prices up and yields down."),
        sources=[WIKI + "United_States_federal_government_credit-rating_downgrades"],
    ),
}
