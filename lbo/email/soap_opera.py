"""5-part SOAP Opera sequence — story-driven post-welcome continuation.

Fires automatically after the 7-day welcome completes (see CHAINS in
lbo.email.chaining). One email per day for five days. Voice continues the
welcome's first-person founder narrator — direct, story-driven, concrete
numbers, no SaaS-bro polish.

Audience framing is broader than just list-building: AI agents, automation,
systems leverage. The agent is the specific instance; the principle is the
hook.

Link placeholders (`LINKS`) are resolved at seed time. Replace COMMUNITY_LINK
and BOOK_CALL_LINK with real URLs before seeding for production.
"""

from __future__ import annotations

from textwrap import dedent

from sqlmodel import Session, select

from lbo.config import brand
from lbo.db import Sequence, SequenceEmail

SOAP_OPERA_SLUG = "soap-opera-5"

_PUBLIC_BASE = "https://listbuilding.mikee.ai"

# Edit these before going live. They get interpolated into every email body.
LINKS = {
    "COURSE_LINK": f"{_PUBLIC_BASE}/course/",
    "AGENT_DOWNLOAD": "{{subscriber.attrs.download_url | default: '/download/#get'}}",  # liquid — gated per subscriber
    "COMMUNITY_LINK": f"{_PUBLIC_BASE}/support/",     # swap when you launch a community
    "BOOK_CALL_LINK": "mailto:mikee@mikee.ai",        # swap when you have a calendar
}


def _l(slug: str) -> str:
    """Resolve a link placeholder. Used inside f-strings as `{_l('COURSE_LINK')}`."""
    return LINKS[slug]


def default_emails(b=None) -> list[dict]:
    b = b or brand
    name = b.name

    return [
        # ─── EMAIL 1 — SET THE STAGE ────────────────────────────────────────
        dict(
            position=1,
            delay_hours=0,
            role="soap-stage",
            subject="Last Tuesday, I billed 73 hours and lost a client anyway",
            preview="The operator who replaced me bills eight. Here's what he had that I didn't.",
            body_md=dedent(f"""\
                Hey {{{{subscriber.first_name | default: "friend"}}}},

                Last Tuesday I billed 73 hours.

                Not "did 73 hours of work." Logged them. Highlighted them in
                Toggl. Sent them on a clean invoice with my logo at the top and
                the wire-transfer instructions at the bottom. The kind of
                invoice you send when you're proud of the week.

                That same Tuesday night I lost my biggest client.

                The email started "we love working with you" — they always do —
                and ended with "we're going to try someone new for Q4." The
                someone new looked twenty-two in his LinkedIn photo. He'd been
                in the industry for eighteen months.

                I drove home that night thinking about everything I'd done that
                week. The campaigns I'd babysat. The Slack threads I'd cleared.
                The 11pm "quick check-in" that turned into a 90-minute scope
                negotiation. The Saturday morning report I rewrote three times
                because the first two felt too thin.

                I'd worked harder than the twenty-two-year-old. I was sure of
                that. I'd worked harder than I'd worked in five years.

                And it didn't matter.

                Because here's what the client wrote, somewhere in the polite
                middle of that email: "We need someone who can move faster."

                Move faster.

                Faster than 73 hours.

                ---

                I want to tell you what I learned that week, but first I have
                to admit something.

                I'd seen this coming. For about six months I'd been quietly
                watching operators younger than me deliver more output with
                less time. They weren't smarter. They weren't more
                experienced. They didn't have better networks.

                They had **systems**.

                Not in the vague Twitter-thread sense. Real systems. A
                lead-magnet that ran while they slept. An email sequence that
                pitched their offer on day seven without them touching it. A
                viral-coefficient watcher that pinged them when the math broke
                and stayed silent the rest of the week.

                Their work *compounded*. Mine evaporated at the end of each
                billable hour.

                The thing about being the most experienced person in a room is
                that you start to believe experience is the moat. It isn't.
                Not anymore. The moat is **what you can do with one Tuesday
                that the rest of us spent in meetings**.

                That's why I built {name}.

                Not because the world needs another tool. The world is choking
                on tools. I built it because I needed *the moat* — the thing
                that would let me, a tired operator who had just lost a
                six-figure client to a twenty-two-year-old, compete on a
                playing field where time alone isn't the game anymore.

                The agent is in your inbox already (look back through your
                welcome sequence — day one has the download link). The
                seven-part free course is at [{LINKS["COURSE_LINK"]}]({LINKS["COURSE_LINK"]}).

                If you've been putting off opening either of them: don't.

                Not because I have a launch window closing. I don't.

                But because every Tuesday you spend doing manual work that an
                agent could do is a Tuesday you're widening the gap between
                you and the operators who figured this out two quarters ago.

                I know how that sounds. I would have rolled my eyes at it six
                months ago.

                ---

                Tomorrow I'm going to tell you about the night that came two
                weeks after the Tuesday I just described. The night I almost
                shut everything down. The one where I sat at my desk at 3 AM
                with three client campaigns half-built and realized I'd
                become the bottleneck I used to make fun of.

                It's not a happy story.

                But it's the one that made me stop hiring and start building.

                Talk soon,
                Your friend at {name}

                **P.S.** — If you only do one thing today, open the
                [agent download]({_l("AGENT_DOWNLOAD")}) link from your day-1
                email and unzip it. You don't have to install anything yet.
                Just look at the file tree. Read the README. Five minutes.
                It'll change the way you read the rest of these emails.
            """),
        ),

        # ─── EMAIL 2 — HIGH DRAMA ──────────────────────────────────────────
        dict(
            position=2,
            delay_hours=24,
            role="soap-drama",
            subject="The 3 AM I almost shut everything down",
            preview="Six clients. Three campaigns missed launch. And I was the bottleneck.",
            body_md=dedent(f"""\
                Hey {{{{subscriber.first_name | default: "friend"}}}},

                Two weeks after the Tuesday I told you about yesterday, I sat
                at my desk at 3 AM and considered shutting down the whole
                business.

                Not "I'm tired, I should quit" tired. I mean: laptop closed,
                refund every retainer, get a job, *shutdown.*

                Here's what 3 AM looked like:

                Six active clients. Three of their campaigns were supposed to
                launch the next morning. All three of them needed something
                from me before they could go live — a final ad approval, a
                pixel install, a hero-image swap. Each one would take about
                fifteen minutes. Forty-five minutes of work total.

                I'd been awake for nineteen hours.

                And I couldn't do any of them.

                Not "couldn't" in the heroic-burnout sense. Couldn't in the
                "my brain has refused to load the relevant ad accounts in this
                tab" sense. Every time I context-switched to a new client, I'd
                forget what I was doing in the previous one. I'd open
                Photoshop and stare at it. I'd retype the same Slack message
                three times because I kept addressing it to the wrong client.

                And the campaigns were all blocked on me.

                That's the part I want you to sit with. Not the tiredness.
                The structural fact:

                **Six businesses were waiting on a single human being who
                could no longer reliably type.**

                That's not a workload problem. It's an architecture problem.

                ---

                The hidden cost of manual work is not the hours you log. The
                hidden cost is that you become a *single point of failure*
                for everyone who depends on you.

                When you're the bottleneck, every client you take on lowers
                the reliability of every other client you have.

                I want to spell that out because it took me three years of
                doing this work to see it.

                Six clients × manual operator = six clients sharing one
                operator's worst day.

                When I had a great day, all six clients got great work.
                When I had a 3 AM day, all six clients got nothing.

                There's no model in business that survives this for long. You
                either:

                1. Stop growing (cap clients at the level you can handle
                   single-threaded — which makes you a glorified freelancer
                   for life), or
                2. Hire someone (which introduces a second human bottleneck,
                   plus the overhead of managing them, plus the risk of them
                   leaving), or
                3. Build systems that don't depend on you being awake.

                I had been doing #1 for years and calling it "lifestyle
                business." I'd tried #2 twice and both times it ended in a
                quiet, polite "we're going to part ways."

                3 AM that night, I finally saw #3 as the only option I had
                left.

                I closed the laptop.

                I drove home.

                I lost two of the three campaigns. The third client extended
                the launch by a week and was, to her credit, gracious about
                it. The other two went to my main competitor.

                ---

                Here's what nobody warned me about the 3 AM moment:

                The expensive cost isn't the lost campaigns. The campaigns
                came back, eventually. Even the clients came back.

                The expensive cost is what burning out *teaches you to
                believe about yourself.*

                After that night I spent six months convinced I was bad at
                business. Bad at the work. Bad at decisions. The story I
                told myself was a *character* story — "I'm not built for
                this" — when the truth was a *structural* story.

                I had architected a business where my body was the only
                production line. When my body failed, the production failed.
                It had nothing to do with my character.

                And I want to be honest: most of the AI-agent marketing copy
                I see today gets this wrong. They tell you AI will help you
                "be more productive." They tell you it'll "save you time."

                Both of those framings keep you at the center of the system,
                doing more, faster.

                That's not the move.

                The move is to **remove yourself from the production line
                entirely**, for the parts of the work that don't need a
                human, so that when your body fails, the business doesn't.

                Tomorrow I'll tell you the shift in framing that made all
                of this work for me. It's a single sentence. It changed the
                way I built {name} and it changed the way I run my own work
                now. I'll get specific — examples, the actual mechanics.

                For tonight: if you have an agent download sitting in your
                inbox from day one, [open it now]({_l("AGENT_DOWNLOAD")})
                and at least unzip it. Read the README on the train home.
                It's a 75 KB file. You can read the whole thing in twenty
                minutes.

                If you've already done that, the
                [seven-part free course]({_l("COURSE_LINK")}) is the
                principled version of the same lesson.

                Talk soon,
                Your friend at {name}

                **P.S.** — A reader emailed me yesterday asking if the agent
                "really" runs without supervision. The honest answer is:
                mostly yes, mostly the parts where supervision wasn't adding
                anything. The first-time login on each platform still needs
                a human (you, in a normal Chrome window, for thirty seconds).
                After that the agent runs unattended. That's the architecture
                shift I'm going to explain tomorrow.
            """),
        ),

        # ─── EMAIL 3 — EPIPHANY ────────────────────────────────────────────
        dict(
            position=3,
            delay_hours=24,
            role="soap-epiphany",
            subject="I stopped hiring. Started building.",
            preview="An agent costs $0/mo. Works while I sleep. The unfair advantage in one sentence.",
            body_md=dedent(f"""\
                Hey {{{{subscriber.first_name | default: "friend"}}}},

                The sentence that changed everything for me was nine words:

                > Most people are hiring. I'm going to build.

                I want to walk you through what that actually means in
                practice, because the first time I heard it, it sounded like
                Twitter-platitude noise. It isn't. There's a specific shift
                inside it.

                When you "hire," you're paying for a human to do work. The
                cost is per hour. The reliability is variable. The leverage
                ends when they go home. They quit eventually. You restart.

                When you "build," you're paying for a system to do work. The
                cost is largely one-time. The reliability is consistent. The
                leverage compounds. The system doesn't quit. It improves as
                you improve it.

                For the last twenty years, "build" meant SaaS. You'd hire
                engineers, write a product, sell it to enough people to cover
                payroll. Build was a multi-million-dollar bet that took two
                years to pay off.

                That's not what build means anymore.

                Build now means: *you wire up an AI agent to do work that
                used to require a person.* The cost is your time over one
                weekend. The infrastructure is free or close to it. The
                leverage starts paying you back the next morning.

                ---

                Three concrete examples. These are the ones I built first
                because they had the cleanest ROI:

                **1. A lead-magnet factory.**

                The work it replaces: research the top 50 books in a niche,
                write descriptions, format a PDF, design a landing page,
                publish. That's roughly a full day of human work, every time
                you want a new lead magnet.

                What the agent does: takes a topic. Runs Perplexity Deep
                Research against it. Has Claude rewrite the result in your
                voice. Generates the PDF. Writes the SEO blog post around it
                with a content-upgrade modal at 80% page depth. Publishes.
                Total wallclock: about eleven minutes per lead magnet.

                I now have lead magnets for niches I'm not even sure I want
                to enter, because creating them is so cheap I'd rather have
                the option than not.

                **2. An email engine that doesn't need me.**

                The work it replaces: write a 7-day welcome sequence, log
                into Kit every week to send the broadcast, manually segment
                subscribers when they click certain links, hand-update the
                "workshop of the month" link in twelve emails when the
                workshop changes.

                What the agent does: stores the sequence in a database.
                Renders Kit-style snippets and Liquid templates on the fly.
                Sends through Resend's API. Listens to Resend's webhook for
                opens and clicks. Auto-tags subscribers based on which link
                they click. Loops them through "cycles" instead of dead-end
                funnels. Pitches them new offers without me writing new
                copy each week.

                The first time I checked my Resend dashboard and saw 47
                emails had gone out overnight while I was asleep, I felt
                two things at once: relief, and a slight disorientation
                about what I was supposed to do with my morning.

                **3. A viral-coefficient watcher.**

                The work it replaces: log into SparkLoop every morning,
                check my giveaway's invite rate and conversion rate,
                multiply them in my head, decide if it's still viral,
                tweak the lander if not.

                What the agent does: pings SparkLoop every six hours,
                pulls the metrics, multiplies them, and stays silent if
                the math is healthy. If the viral coefficient drops below
                1.0 for 24 hours, it emails me five concrete tweaks ranked
                by expected lift. It doesn't ping me when there's nothing
                to do.

                That last part is the secret. **The agent that knows when
                NOT to wake you is more valuable than the agent that does
                more work.** Attention is the scarce resource. Build to
                conserve it.

                ---

                Now — and this is the part that took me longest to
                internalize — none of these three agents are individually
                impressive. They each do one boring job. None of them
                "uses AI" in the visible, demo-worthy sense.

                The leverage is in the *integration*. Five boring agents
                wired together do the job of a six-person team.

                That's it. That's the whole opportunity I see for the next
                five years.

                Not "use AI to write your emails." Not "ask ChatGPT to
                summarize your meetings." Those are improvements at the
                margin.

                **Wire boring agents into a system that runs without you.**
                That's the change.

                If you've downloaded the agent, all five of these examples
                are already in the ZIP — they're in `lbo/agents/`. Open the
                folder. Each one is a single Python file. Read it. You'll
                see how mechanical it actually is.

                If you haven't downloaded yet, [grab it now]({_l("AGENT_DOWNLOAD")})
                — or if you want the principles before the code, the
                [seven-part free course]({_l("COURSE_LINK")}) has a
                stand-alone lesson for each agent.

                Tomorrow I want to show you what changes when you actually
                live like this. Not the productivity-tweet version of
                what changes. The mundane, lifestyle-level shifts that
                snuck up on me three months in.

                Talk soon,
                Your friend at {name}

                **P.S.** — The hardest part of switching from "hire" to
                "build" isn't the technical work. It's the
                psychological work. Doing things by hand makes you feel
                productive. Watching an agent do them for you feels, at
                first, like you're not earning your day. That feeling
                fades. I promise.
            """),
        ),

        # ─── EMAIL 4 — HIDDEN BENEFITS ─────────────────────────────────────
        dict(
            position=4,
            delay_hours=24,
            role="soap-benefits",
            subject="Mornings without a Slack ping",
            preview="What changed when the agents took over the busywork.",
            body_md=dedent(f"""\
                Hey {{{{subscriber.first_name | default: "friend"}}}},

                Three months after I stopped hiring and started building,
                I noticed something strange.

                I'd stopped checking Slack first thing in the morning.

                Not as a discipline thing. Not because I'd read a productivity
                book. I'd just… stopped. I'd wake up, make coffee, sit by the
                window, and read for forty minutes before I opened a laptop.
                The compulsion to check had gone away.

                It took me a while to figure out why.

                The reason was: there was nothing in Slack waiting for me. The
                agents had already handled it. Three campaigns had launched
                overnight. Forty-seven welcome emails had gone out. A
                SparkLoop watcher had checked the viral math twice in my
                sleep and stayed silent because everything was on track.

                For the first time in seven years of running operator
                businesses, my morning didn't start with somebody else's
                emergency.

                ---

                Here's what I want to tell you about that, because nobody
                warned me:

                **The biggest benefit of building agents isn't productivity.
                It's cognitive surplus.**

                When you stop being the bottleneck, you have brain left over
                at the end of the day. Brain you didn't know you had. Brain
                you'd been spending for years on busywork you'd convinced
                yourself was strategic.

                I started reading again. Real books, not Twitter threads.

                I started thinking about second-order questions in my
                business. Not "how do I get more leads" — I'd been working
                on that one for a decade — but "what would my business look
                like if I had ten thousand leads tomorrow morning, and was
                that actually the constraint I should be solving for?"

                I started turning down clients. Not because I had too many.
                Because for the first time I could feel which ones would
                drain my new surplus and which ones would compound it.

                The lifestyle changes that come with this — and I want to
                be careful here, because every guru on the internet promises
                "lifestyle changes" — they're not the four-hour-workweek
                fantasy. I still work full days. I still answer emails. I
                still have client emergencies, and they still require human
                attention.

                What's different is **which** work I'm doing.

                ---

                Let me make this concrete with a story I'll keep
                anonymous because the operator didn't ask to be a case
                study.

                An operator I talked to runs four newsletters from one
                laptop. None of them are huge. Together they pay him a
                comfortable living. Pre-agent, he was working roughly 55
                hours a week. Three of the four newsletters had been
                stuck at the same subscriber count for nine months
                because he simply didn't have time to write the welcome
                sequences they needed.

                He wired up an agent to do four things:

                - Write the welcome sequence draft from each newsletter's
                  three best back issues (he edited; the agent didn't ship
                  raw).
                - Generate one new content-upgrade lead magnet per
                  newsletter per month.
                - Manage the email send schedule across all four lists.
                - Watch the SparkLoop math on a giveaway he was
                  experimenting with.

                Three months later: each newsletter had a working welcome
                sequence. Two of the four had broken out of their
                subscriber plateau. He was working forty hours a week
                instead of fifty-five. The fifteen hours he reclaimed
                weren't pointed at "more newsletters." They were pointed
                at his daughter.

                That's the part I think most "AI productivity" content
                misses. It's not that the agents make you a workaholic
                who can scale to ten newsletters. It's that they let you
                stop being a workaholic at all, and choose what to do
                with the surplus.

                ---

                Some of the unexpected benefits I noticed over the first
                six months:

                **Better client work.** With surplus brain at the end of
                the day, the strategy for my biggest client got noticeably
                sharper. The hand-cranked work was no better than before;
                the *thinking* was different.

                **Faster sales.** This one shocked me. When you can
                deliver demos and proposals in hours instead of days, the
                close rate goes up. Not because you're more persuasive.
                Because the prospect's competing alternatives have
                slower turnaround.

                **Calmer launches.** A campaign launch night used to be
                a five-hour war room. Now it's a check-in, a
                deploy-confirmation, a smoke-test from the agent, and an
                early bedtime. The agents do the smoke tests; I read
                the report and authorize.

                **A bigger list of "I don't have to do that."** Once you
                see one part of the work hand off cleanly to an agent,
                you start seeing other parts you'd accepted as inevitable.
                Status updates. Recurring weekly reports. Newsletter
                tagging. Cold-DM templating. Each one is its own small
                liberation.

                **A shift in what 'expensive' feels like.** Pre-agent, an
                hour of my time was the most expensive resource in my
                business. Post-agent, an hour of my *attention* is. The
                agents are cheap; the human deciding what they should do
                is the bottleneck I now optimize.

                ---

                I want you to imagine your first month with this in place.

                The day-1 download from your welcome sequence has set up
                the first agent. The lead-magnet factory has shipped three
                lead magnets while you slept. The email engine is running
                a welcome sequence to the new subscribers those magnets
                pulled in. The viral-coefficient watcher is silent because
                your giveaway math is healthy.

                You wake up on a Saturday and read by the window for forty
                minutes before you touch a laptop.

                That's the version of operating I'm pitching you. Not the
                "ten-times your output" version. The "stop being the
                bottleneck" version.

                If you haven't run the
                [agent download]({_l("AGENT_DOWNLOAD")}) yet, that's the
                next step. The
                [seven-part course]({_l("COURSE_LINK")}) is the principled
                walkthrough.

                Tomorrow I'm going to write about timing — specifically,
                why the next twelve months are the window for getting this
                built, and what it costs to wait. I want to be careful with
                that email because I don't trade in fake urgency. The
                urgency in this case is structural. I'll show you the
                math.

                Talk soon,
                Your friend at {name}

                **P.S.** — If a specific part of your operator life is
                burning you out and you want to know if an agent can do
                it: reply to this email. I read every reply. If I can't
                point you at the right module in {name}, I'll tell you
                straight. There's plenty I haven't built yet, and I'd
                rather you not waste a weekend installing something that
                doesn't solve your problem.
            """),
        ),

        # ─── EMAIL 5 — URGENCY + CTA ───────────────────────────────────────
        dict(
            position=5,
            delay_hours=24,
            role="soap-urgency",
            subject="The window is closing — fast",
            preview="The operators who learn this in 2026 own the next five years. I'll show you the math.",
            body_md=dedent(f"""\
                Hey {{{{subscriber.first_name | default: "friend"}}}},

                Quick recap before I get to the point of this email.

                Email 1: I told you about losing my biggest client to a
                twenty-two-year-old, despite billing 73 hours that week.

                Email 2: I told you about the 3 AM I almost shut everything
                down, and the structural realization that experience isn't
                the moat — systems are.

                Email 3: I gave you the nine-word shift. Most people are
                hiring. I'm building. With three concrete examples of what
                that means.

                Email 4: I told you what the first three months of operating
                with agents actually feels like. Cognitive surplus. Better
                strategy. Earlier bedtimes. A bigger list of "I don't have
                to do that."

                Today I want to talk about why I think the operators who
                learn this in the next twelve months are going to do
                disproportionately well, and what it's actually costing
                you to wait.

                I'm going to keep this short.

                ---

                I don't believe in fake urgency. I don't have a launch
                window closing tomorrow. The agent is free. The course is
                free. The download will be on this server in 2027 and I'll
                still be sending these emails.

                What I do believe is that there's a real, structural
                window — not a marketing-timer window, a market-dynamics
                window — and it's closing.

                Three pieces of math.

                **One: agent capability is doubling, not improving.**

                The Claude / GPT / Gemini class of models has been roughly
                doubling in "useful for autonomous work" capability every
                six months for the last two years. That's not a trend I'm
                inventing — anyone running production agents has felt it.
                What an agent could not do reliably in March it can do in
                September.

                This means: every six months you wait, a new layer of
                work that used to need a human becomes one-shot
                automatable. The operators who start building today learn
                the *architecture* — how to wire boring agents together —
                while the capability scales up underneath them.

                The operators who wait six months will be trying to learn
                the architecture *and* keep up with new capability *and*
                catch up to the early movers' compounding lead. Same way
                the people who learned SEO in 2010 had a structurally
                different career than the people who tried to learn it in
                2018.

                **Two: the market is repricing operator time.**

                I'm seeing this on my own client roster. The freelance
                rate for "an operator who does the work" is sliding
                downward. The rate for "an operator who builds the
                system that does the work" is sliding upward. Twelve
                months ago I'd have called this a hunch. Now I'd call it
                visible.

                The kid who replaced me on that Tuesday client charges
                slightly less than I did. But he bills *eight hours a
                week* on that account, where I was billing twenty. His
                effective rate per logged hour is about 2.5× mine.

                That spread is going to widen.

                **Three: the people you're competing with are getting
                better at this faster than you think.**

                Not the people you can see — the famous Twitter operators
                with the screenshot threads. Those people have always been
                marketing themselves. They're not the threat.

                The threat is the quiet operator three time zones over
                who's been building agents on weekends since last spring
                and is about to start undercutting your retainers next
                quarter.

                You won't see them coming. You'll just notice, six months
                from now, that the client you thought was loyal is
                quieter than usual, and then one day there's an email
                that says "we love working with you, but…"

                ---

                Here's what I'd do in your position. Three steps. Today.

                **One: download the agent.**

                If you haven't already,
                [grab the ZIP]({_l("AGENT_DOWNLOAD")}). Unzip it. You don't
                have to install anything yet. Just look at the file tree.
                Read one of the agents in `lbo/agents/`. The whole project
                is about 75 KB and you can read it in twenty minutes. It
                will demystify what you're actually getting into.

                **Two: read the first three lessons of the course.**

                [Lesson 0]({_l("COURSE_LINK")}00-quickstart/) is the
                fifteen-minute install. Lesson 1 is the lead-magnet
                framework. Lesson 2 is the email engine. Three lessons.
                Less than forty-five minutes of reading. By the end you'll
                know whether you want to be part of this or not.

                **Three: pick one job that's burning you out and decide if
                you can automate it this weekend.**

                Not your whole operation. One job. The one that, if it ran
                without you for the next four weeks, would give you back
                your evenings.

                If the answer is "yes, this weekend" — do it. If it's
                "no, I need help" — reply to this email or
                [email me directly]({_l("BOOK_CALL_LINK")}). I read every
                reply.

                That's the whole plan.

                Not a $999 program. Not a closing offer. Not a webinar
                with a fake countdown timer at 11:59pm tonight.

                Just: read the code, read the course, build one thing this
                weekend.

                If you do those three things and the agent is still not
                useful to you, fork the repo and burn it down. It's MIT.
                You don't owe me anything.

                ---

                Last thing.

                I started these emails with a Tuesday I'd rather forget —
                73 hours, lost client, late-night drive home. I want to
                end with a Tuesday from last week.

                Last Tuesday I worked five hours. Two of them on a single
                strategic decision for a client. Three of them on this
                very email you're reading. The agents handled everything
                else. The Slack ping count for the day: four. Three of
                those were from one client. One was my wife asking what
                I wanted for dinner.

                That's the Tuesday I'm pitching you.

                You don't get there by working harder. You get there by
                building a system where you don't have to.

                The window for getting in early on this is open right
                now. It'll be open in six months. It will be measurably
                less open in eighteen.

                Talk soon — and seriously, hit reply if anything in this
                sequence sparked something. I read every email.

                Your friend at {name}

                **P.S.** — If you only do one thing today: hit reply and
                tell me the one job in your operator life that's burning
                you out the most. That's it. One sentence. I'll write
                back with the specific module in {name} that handles it,
                or the honest answer that no one has built it yet. Either
                way you'll have spent thirty seconds and learned more
                about your own bottleneck than most operators do in a
                quarter.
            """),
        ),
    ]


def seed_soap_opera(session: Session) -> Sequence:
    seq = session.exec(select(Sequence).where(Sequence.slug == SOAP_OPERA_SLUG)).first()
    if seq:
        return seq
    seq = Sequence(
        slug=SOAP_OPERA_SLUG,
        name="SOAP Opera (5-part story sequence)",
        description="Set stage → drama → epiphany → benefits → urgency. Fires after welcome-7day completes.",
        is_cycle=False,
    )
    session.add(seq)
    session.commit()
    session.refresh(seq)

    for ed in default_emails():
        session.add(SequenceEmail(sequence_id=seq.id, **ed))
    session.commit()
    return seq
