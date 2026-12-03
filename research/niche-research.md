# Niche Research: High Volume, Low Competition, Outliers

*Data pulled 2026-12-03. Google data: DataForSEO (US, English unless noted; monthly volumes Nov 2025–Oct 2026). Social and YouTube data: vidIQ (TikTok, Instagram Reels, YouTube Shorts, Sep–Dec 2026). Raw keyword set: [`data/genre-keywords-us-2026-12.csv`](data/genre-keywords-us-2026-12.csv) (~250 terms).*

## How to read the numbers

| Column | Meaning |
|---|---|
| **median** | Median monthly Google searches over 12 months. More robust than the average, which one spike can inflate. |
| **momentum** | Average of the latest 3 months (Aug–Oct 2026) vs. the first 3 months a year earlier (Nov 2025–Jan 2026). |
| **spike** | Peak month ÷ median month. Above ~3 means one event (a release or viral moment) is driving the number. |
| **KD** | DataForSEO keyword difficulty, 0–100 (how hard it is to rank on Google). ≤20 counts as low competition. A score of 0 or blank means **no data**, not "easy". |
| **App supply** | How crowded the genre already is on ReelShort/DramaBox. App sites are blocked from this session, so this comes from published genre surveys and from what shows up as TikTok/Reels outliers. Treat it as a rough guide. |

## What changed from the first pass

1. **Added ~95 genres the first pass never measured.** A tool output cap had dropped them. Horror looked like one of the strongest clusters, **but see the microdrama-only check below: that was fan-base demand, not microdrama demand.**
2. **Switched to median volumes and flagged spikes.** "office romance" (spike ×29.5), "Hallmark Christmas movies" (×20), "heated rivalry" (×10, now −91%) and "hockey romance books" (×11, −90%) are event-driven, not steady demand.
3. **Corrected the queer/BL wildcard downward.** The "Heated Rivalry" wave peaked and is now fading fast.
4. **Added social-platform outliers.** These shows are found on TikTok and Reels, not Google, so outlier posts are the strongest available signal of what audiences actually watch.

## Niche clusters (summed median monthly searches): general genre audience, not microdrama-specific

| Cluster | # terms | Demand | Median KD | Momentum | App supply | Verdict |
|---|---|---|---|---|---|---|
| **Romantasy / fantasy romance** | 15 | **1.08M** | 11.5 | +35% | Medium, rising (AI fantasy shows now breaking out on TikTok) | ✅ Pilot #1 |
| **Horror / supernatural** | 11 | **971K** | 17.5 | **+68%** | **Very low** ("horror short drama" ≈10 searches/mo) | ✅ Pilot #2 candidate (new) |
| **Psychological / domestic thriller** | 18 | 239K | **8** | +29% | **Very low** original supply; outliers are mostly clips of existing films and TV | ✅ Pilot #2 candidate |
| Black-led drama | 7 | 257K | 9 | +44% | Crowding (NBCU/Will Packer "June", Mansa, Issa Rae × PineDrama) | ⚠️ Strong demand, funded entrants |
| Mafia / crime | 7 | 183K | 4 | −11% | Medium (mafia is a standing app trope) | 🟡 Easy to rank for, but flat |
| Spanish telenovela | 3+ | 71K (+ ~20K in Spanish) | 24 | +5% | Low | 🟡 Second wave: Spanish dubs |
| Faith / Christian | 5 | 59K | 4 | −18% | Low | ⚠️ Viewers likely to reject AI-made content |
| Western / cowboy | 4 | 57K | 9 | +5% | Low | 🟡 Smaller, flat |
| Queer / BL / sapphic | 8 | 25K | 6 | −13% | Very low | 🟡 Small; Heated Rivalry wave fading |
| Billionaire / CEO / werewolf | 6 | 7K | none | +6% | **Saturated** (~30% / ~20% of app titles) | ❌ Avoid as the lead |

## Top individual keywords: high volume, low competition

KD ≤ 20 and median ≥ 4K searches a month, with spike-driven terms excluded.

| Keyword | Median/mo | Momentum | KD | Cluster |
|---|---|---|---|---|
| fae | 165,000 | 0% | **2** | Romantasy |
| prison movies | 100,250 | −20% | **2** | Crime |
| fallen angel | 82,250 | −6% | 9 | Romantasy |
| zombie movies | 82,250 | +37% | 16 | Horror |
| vampire movies | 74,000 | +67% | 14 | Romantasy / Horror |
| isekai | 74,000 | +15% | 9 | Fantasy (reincarnation trope) |
| haunted house movies | 40,500 | **+63%** | **3** | Horror |
| western movies | 33,100 | +19% | 9 | Western |
| hades and persephone | 27,100 | +40% | 5 | Romantasy |
| dark romance | 24,650 | +32% | 14 | Romantasy |
| survival movies | 24,650 | +40% | 19 | Horror |
| werewolf movies | 22,200 | **+127%** | **2** | Romantasy / Horror |
| mafia movies | 22,200 | +22% | 3 | Crime |
| psychological thriller | 18,100 | +50% | **6** | Thriller |
| thriller mystery movies | 18,100 | +17% | 10 | Thriller |
| gangster / mob movies | 18,100 | +15% | 4–5 | Crime |
| new thriller movies | 14,800 | +6% | 3 | Thriller |
| serial killer movies | 14,800 | +9% | **1** | Thriller |
| enemies to lovers | 12,100 | **+124%** | 6 | Romantasy |
| romantasy | 12,100 | +43% | 17 | Romantasy |
| good thriller movies | 12,100 | 0% | 3 | Thriller |
| thriller series | 8,100 | +50% | 4 | Thriller |
| western series | 8,100 | +23% | 1 | Western |
| short horror stories | 6,600 | +26% | **2** | Horror |
| thriller tv shows | 6,600 | 0% | 4 | Thriller |
| whodunit | 4,400 | +31% | 18 | Thriller |

Large terms that are rising, but with higher or unknown KD:
- **horror movies**: 550K, +79%, KD 28.
- **true crime**: 40.5K, +108%, KD 28.
- **ACOTAR**: 110K median, recent 260K (+136%), KD 27. Likely driven by adaptation news.
- **fourth wing**: 201K, +31%.
- **narcissist**: 673K, KD 34. A good hook theme for thrillers.

## Outliers

### Rising Google searches

| Keyword | Signal | Read |
|---|---|---|
| **ai short drama** | 30 → 5,400/mo (+53,900% YoY) | The category label is catching on. Searches for "ai drama" rose 260 → 12,100. |
| **bl short drama** | +878% YoY (390/mo) | Fastest-growing genre + "short drama" query. Small, but rising. |
| **vampire short drama** | +800% YoY (50/mo) | Supernatural is the growth corner within apps. |
| **the dating app killer** | ~40K/mo recently (spike ×128) | A real-world/true-crime moment. Proof that the "dating-app danger" thriller premise hooks people. |
| **psychological romance thriller books** | +2,208% | The dark-romance × thriller hybrid is surging on BookTok. |
| **witch movies** | +168% | Rising fast. Fits both romantasy and horror. |
| **how to cancel reelshort subscription** | +1,275% YoY | Paywall fatigue. Supports a free-first, ad- or web-supported model. |
| **fake dating** | +390% momentum | A rising romance trope. Pairs with any genre. |

### TikTok / Instagram Reels breakouts

Outlier score = the post's views ÷ the creator's median views.

**Romantasy: strongly validated, and AI-made shows are already winning:**
- *The Banished Bride Accepts the Dragon's Rejection*: AI fantasy, **3.4M views, 2,636×**
- *The consort selection was her only chance…* (fated queen + wolf pup): AI, 2.8M, 1,305×
- *Ep11–20, Sent As A Sacrifice, She Became The Queen*: 1.2M ×2, 646–746×
- *The Dragon Maid's Hidden Heir*: 2.2M, 744×
- *Rejecting My Five Female Mates*: AI, 591K, 1,109×
- Dragon-king birth trailer (AI): 294K, 1,207×; vampire "triplets" series (AI): 432K, 911×
- Indie romantasy author promos made with AI or animatics: 100–430× (e.g. a Fourth Wing AI fan scene, 216K)

→ **Hot tropes:** rejected/fated mate + dragon, sacrifice bride → queen, hidden heir or dragon baby, vampire. **Warning:** these shows are now crowding in quickly. NetShort and DramaBox-style channels are already posting them, so to stand out we need quality and a Western BookTok sensibility.

**Thriller / horror: big audience, but almost no original serialized supply:**
- A Lifetime-movie clip (*The Girl Who Escaped*): **15.3M views, 1,325×**; another Lifetime clip: 4.1M, 241×
- Clips from the film *Remain Calm*: 3.1M (98×) and 1.1M (212×); edits of the TV series *FROM*: 314K (284×); a "monsters at night" recap: 2.1M (1,070×)
- An animated "**What if one look could infect you?**" choose-your-path series: 2.7M, 225×
- An original serialized "missing boyfriend" thriller skit: **1M, 6,909×**
- A "Demon inside him" supernatural romance-thriller series: 1.8M, 365×

→ Most thriller and horror outliers are **recaps of existing films and TV**. Audiences are hungry for the genre, and almost no one is making **original serialized short thrillers or horror**. That is the clearest gap we found.

**General short-drama outliers (the saturated mainstream):**
- Cheating, mistress, divorce and "he chose her" melodrama dominates (the YouTube Shorts sample is about 80% this; AI versions also break out at 278–4,051×).
- Black-led indie soap dramas on Instagram are breaking out hard: @iamtiffanyvale at **4,721×**; *Entangled Stories* at 3.9M (145×). That's real demand, but funded studios just entered.
- A male power fantasy ("system", cheat-code wealth): 829K, 298×. This is a growing male-audience niche.

### YouTube rising searches (vidIQ, past month)

- "**what if your crush could feel everything**": +6,871%, ~560K searches/mo, US 26% of searches. This is an interactive POV / "what if" animated story **format**.
- "**the hunting wives**" / "hunting wives": +585–645%, US the top market. A steamy suburban psychological thriller is rising.
- The rest of the list is dominated by Pakistani TV dramas, which aren't relevant to our US target. Worth noting as a separate South Asian diaspora market.

## View-based check: what US audiences actually watch (added 2026-12-03)

Search volume for genre terms is low because microdrama is found through ads and feeds, not search. So this check measures **views** instead.

**Method:**
- 10 genre searches on vidIQ over the last 90 days: TikTok and Instagram scored for a US audience, plus YouTube Shorts from English-language, US-based channels.
- Top 30 posts per platform per genre, pooled and de-duplicated: 600 posts.
- Kept **253 serialized microdrama posts** (episodes and app clips). Dropped trailers, film recaps, book promos and one-off skits.
- Tagged each post's genre from its caption and description, with manual fixes.
- Data: [`data/microdrama-views-by-genre-us-2026-12.csv`](data/microdrama-views-by-genre-us-2026-12.csv) and the post list in [`data/microdrama-posts-us-2026-12.csv`](data/microdrama-posts-us-2026-12.csv).

| Genre group | Serialized posts | Views (90 days) | Share | Median views | 10×+ breakouts |
|---|---|---|---|---|---|
| Romance: CEO, revenge, family, taboo, mafia, untagged | 188 | 212.5M | 87.3% | 472K | 90 |
| Paranormal & fantasy romance (dragon/fae 7.1M, werewolf 6.2M, vampire 0.4M) | 34 | 13.8M | 5.7% | 224K | 15 |
| Queer / BL / sapphic | 20 | 7.9M | 3.2% | 218K | 9 |
| Thriller (domestic / psychological) | 8 | 5.9M | 2.4% | 899K | 4 |
| **Horror** | **3** | **3.4M** | **1.4%** | 1.1M | 2 |

Named romance subgenres: revenge/cheating 22.0M (26 posts), billionaire/CEO 21.2M (28), taboo 6.6M (4), mafia 5.9M (18). 64% of all views come from app clips whose captions give no genre ("Tap to watch the full episode").

**What it means:**
1. **Romance is about 93% of US microdrama views.** This confirms the search data: horror is not the lead.
2. **Horror is a supply gap, not proven demand.** The horror search returned 60+ posts with 73M views, but almost all were Netflix/HBO/Peacock trailers, horror short films, recaps and doorbell-camera skits. Only 3 were serialized, and they each did about 1M views ("The Last Stop" Part 6, 241×; "still creepy… part 5", 103×; "Only I Can See My Dead Daughter" EP1). Serialized horror on TikTok is worth a **low-cost test**, but whether viewers would pay per episode is still unknown.
3. **Thriller has the same pattern** (few posts, 899K median), with US-made domestic-thriller serials such as "Episode 9 · Thursdays" (1M) and "The Mirror – Part 15" (1M). This supports **Pilot #2 as a revenge/toxic-marriage thriller**, because revenge/cheating is also the largest named romance subgenre (22M).
4. **Paranormal romance is smaller than revenge or CEO, but nearly all Western-made** (31 of 34 posts not imported), with a 10×+ breakout rate of 44%. It's the niche where an AI-native US studio can stand out, so it stays Pilot #1. Expect a smaller but more distinct audience than revenge melodrama.
5. **Queer:** the biggest views are Asian imports (iQIYI, GMMTV, Youku). The US sapphic series "What If" S2 gets about 1M per episode. Keep it as a test.

**Limits:** semantic search returns the top 30 most relevant posts per query, so this is a sample of breakout content, not a market census. Genre tags come from captions.

## Microdrama-only check: should horror lead? (added 2026-12-03)

**Short answer: no.** The earlier horror numbers measured the **horror fan base** (books, films, scary-story narration), not demand for **horror microdrama**. When the search is limited to microdrama, horror barely registers.

**What I re-ran (US only):**
- Every US Google query containing "reelshort", "dramabox", "short drama", "mini drama", "micro drama" or "vertical drama": **2,283 queries** (only the "short drama" seed was capped, at 1,000 of 1,182).
- 400 explicit genre × format queries: 50 genres × 8 format words, e.g. "horror short drama" or "werewolf reelshort".
- vidIQ US YouTube volumes for the genre phrases linked to "short drama" and "mini drama", plus direct checks on "horror short drama", "werewolf drama", "mafia drama" and "vampire drama".

Data: [`data/microdrama-genre-us-2026-12.csv`](data/microdrama-genre-us-2026-12.csv)

**US Google, genre + microdrama word (median monthly searches, summed):**

| Genre | Searches/mo | Top query | YoY |
|---|---|---|---|
| **Queer / BL / sapphic** | **1,275** | bl short drama (355), gay short drama (320), gay vertical drama (260) | **+878%** (bl short drama) |
| Werewolf / alpha | 240 | werewolf short drama (140) | flat; alpha +75% |
| Mafia | 190 | mafia short drama (140) | +189% |
| Thriller / mystery | 65 | thriller short series (40), may not be microdrama | n/a |
| Vampire | 60 | vampire short drama (50) | +800% |
| Billionaire / CEO | 40 | ceo short drama (20) | n/a |
| **Horror** | **~20** | horror short drama (10), horror short series (10) | sparse |
| Ghost, zombie, haunted, supernatural, paranormal, monster, demon, witch, dragon, fantasy, romantasy, fae, faith, western, Spanish, Black | **no data** | below DataForSEO's floor | |

**US YouTube, microdrama genre phrases (monthly US searches):** dark romance 52.6K · revenge story 50.8K · revenge drama 42.4K · toxic relationship 41.0K · romance drama 40.4K · CEO drama 36.4K · billionaire drama 31.5K · millionaire story 29.2K · mafia drama 20.1K · forbidden love 18.5K · crime drama 14.5K · fantasy drama 10.7K · CEO romance 8.3K · werewolf romance 6.5K · vampire drama 3.4K. **"horror short drama": under 750/mo worldwide.** The 530K "short horror" and 520K "horror stories" figures are for horror short films and narration, a different format.

**What US viewers actually search for in microdrama is show titles.** Of about 74.7K monthly title-style searches, the ones whose genre is readable are mostly romance:
- taboo/forbidden ("Road of Lust", "Kissing the Wrong Brother")
- paranormal romance ("Deny Me, Dragon King", "Seductive Demon", "The Alpha's Broken Mate")
- maid-to-wife / arranged marriage
- revenge/regret
- hockey romance ("Revenge Puck")

About 61% of title volume couldn't be classified from the title words alone, so treat these shares as rough. Horror-sounding titles are rare. The largest, "Weeping Bones" (1.6K), couldn't be verified as horror.

**Conclusion:**
1. **Romance is the engine of US microdrama.** Paranormal romance (werewolf, vampire, dragon king, demon) is the in-format version of romantasy, so **romantasy stays Pilot #1**, framed as paranormal/fantasy *romance*, not fantasy.
2. **Pilot #2 shifts from a "psychological thriller" to a revenge / toxic-marriage thriller.** "Revenge drama", "revenge story" and "toxic relationship" are among the largest microdrama phrases on US YouTube (40–50K each). Explicit "thriller short drama" search is tiny. Keep the Lifetime-style look, but make the story a romance-revenge arc.
3. **Horror drops from "strong alternate" to "unproven"** as a microdrama genre. Its huge audience lives in horror short films and narration (free, ad-supported). Use supernatural elements inside romance (curses, demons, vampires) instead of straight horror. A stand-alone horror series is a separate YouTube play, not a microdrama app play.
4. **New: queer/BL** is the largest and fastest-growing explicit microdrama genre search (+129% to +878% YoY), with little competition. It earns a low-cost test slot.

## US-only view (added 2026-12-03)

All Google numbers in this doc were already **US-only** (DataForSEO, United States, English). Two parts were not: the social outliers below came from a mixed global pool, and the vidIQ "rising" list was global. Both have been redone for the US:

**US YouTube search volume (vidIQ, US only, per month):**

| Query | US searches/mo | Query | US searches/mo |
|---|---|---|---|
| short horror | 530,855 | ai micro drama | 128,129 |
| horror stories | 520,015 | family drama | 107,212 |
| horror short film | 389,569 | ai short drama | 92,413 |
| scary stories | 362,496 | thriller movies | 62,740 |
| short drama | 315,602 | revenge story | 50,780 |
| creepypasta | 288,025 | acotar | 49,927 |
| horror shorts | 177,194 | fourth wing | 30,861 |
| drama series | 172,144 | romantasy | 20,391 |
| billionaire drama | 31,459 | psychological thrillers | 13,133 |

→ These are **general** genre searches. Horror's ~2M are for horror short films and narration, not microdrama (see the microdrama-only check above). Romantasy's demand sits mainly on Google and BookTok, not YouTube. **Platform plan: paranormal romance → TikTok + Reels + YouTube Shorts; revenge/toxic-marriage thriller → YouTube + Facebook/Reels (strong revenge-drama search on YouTube).**

**US-made outliers only (US creators, US casts):**

| Title / channel | Genre | Views | Breakout |
|---|---|---|---|
| "Close to Her" Ep 5 (Black indie AI series, IG) | Relationship drama | 177K | **4,721×** |
| "The Beautiful Lie" Ep 4 | Relationship drama | 118K | 885× |
| @reelzelina maid skit | Live-action skit | 864K | 521× |
| SaltyTV (live action) | Soap / Lifetime look | 2.1M | 348× |
| "Never Cheat On Your Wife" (AI photoreal) | Domestic drama | 8.4M | 278× |
| "Familiar Feelings" (Nox, dark-fantasy author) | **Romantasy** | 59K | 104× |
| "He's a Dragon" (Novdrama) | **Romantasy** | 12K | 99× |
| DramaBox US original key art | Taboo romance | 4.5M | 66× |
| "Hoe-lloween" | Black ensemble comedy-drama | 1.1M | 54× |
| Found-footage horror (Pockett, 593 subs) | **Horror** | 112K | 33× |
| DramaBox AI "King Regrets, She Rules" (US-targeted) | Romantasy | 96K | 40× |
| "Mrs. Blaire" (sapphic, prestige look) | Romance | 68K | 8× |

**Caveat:** many YouTube channels registered in the US are clip channels for Chinese apps (HotDrama, Linnea Theatre, Cloudrealm). We excluded them as US-made, though they do show what US viewers are served. Several romantasy and thriller outliers in the global list below (e.g. *The Banished Bride…*, the "missing boyfriend" skit) could not be confirmed as US-made; treat them as format signals, not US proof.

**US rising searches:** from the global rising list, the US-led entries are "**the hunting wives**" (US is the #1 market) and "**what if your crush could feel everything**" (US = 26% of searches). The Pakistani-drama entries are not US and should be ignored.

Visual board with charts and US frames: [`us-visual-board/index.html`](us-visual-board/index.html).

## Recommendation (revised after the microdrama-only check)

| Priority | Niche | Why |
|---|---|---|
| **Pilot #1** | **Paranormal / fantasy romance (romantasy)**: fated mate, dragon king, vampire, demon, "sacrifice bride → queen" | It's in-format: werewolf, alpha, vampire and dragon-king titles are already searched by name, and vampire short drama is +800% YoY. There's a big book fan base (1.08M/mo, KD 11.5), and AI gives us a cost edge on worlds. We must stand out on quality. |
| **Pilot #2** | **Revenge / toxic-marriage thriller, Lifetime-style for women 25–54** ("my perfect husband", the other woman, the new neighbor) | Revenge and toxic-relationship phrases are among the top US microdrama searches on YouTube (40–50K/mo each). It's the apps' core audience. A thriller look plus a romance-revenge arc sets us apart from the flat melodrama. |
| **Test** | **Queer / BL romance** | Largest and fastest-growing explicit microdrama genre on US Google ("bl short drama" +878% YoY, "gay vertical drama" +256%); little competition. |
| Format test | **Interactive "what if" / choose-your-path** episodes | Clear outlier on YouTube and Instagram; works with any genre. |
| Test (supply gap) | **Serialized horror on TikTok** | Almost no microdrama searches (~10/mo), and only 3 serialized horror posts in the view sample, though each did about 1M views. Cheap to test; whether viewers will pay is unproven. |
| Later | Mafia romance (+189% YoY), Spanish dubs, hockey romance, male power fantasy | Cheap to add once the pipeline exists. |

**Avoid leading with:** generic billionaire/CEO and cheating melodrama. Demand is big, but so is supply from every app; ~30% of app titles are billionaire.

## Caveats

- Google searches show **interest in the genre**, not willingness to pay per episode.
- Outlier scores measure a post against its creator's own median views. Small accounts can show very large multiples.
- App-supply estimates come from small samples and social observation, not a catalog count (app sites are blocked from this environment).
- KD of 0 or blank means DataForSEO had no difficulty data.

## Sources

- DataForSEO Labs and Google Ads (search volume, KD, keyword ideas) and vidIQ (YouTube rising keywords, YouTube Shorts outliers, TikTok/Instagram outlier search), pulled 2026-12-03.
- App genre share: [Vertical Charts trope data](https://verticalcharts.com/micro-drama-tropes-vertical-52-billionaire-hidden-identity-werewolf-data/), [Reelytics genre trends](https://www.reelytics.io/blog/winning-genres-short-form-drama-2026).
- Black-led entrants: [Variety: NBCU/Will Packer](https://variety.com/2026/tv/news/nbcuniversal-black-vertical-drama-will-packer-1236950237/), [TheWrap: Mansa](https://www.thewrap.com/industry-news/business/mansa-to-produce-10-original-microdramas-black-stories-exclusive/), [Vertical Haus: Hoorae × PineDrama](https://verticalhaus.ai/blog/micro-drama-breakdown-july-1-2026).
- Audience: [Variety: men flock to microdramas](https://variety.com/2026/tv/news/microdramas-men-romance-sunday-holywater-my-drama-my-muse-1236819953/).
