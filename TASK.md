# Nightly job: make today's bubble-wrap TikTok slideshows

You are running unattended for Vyom's TikTok account (luvsic_tiktokshop). Make today's posts and
queue them in Buffer as **Notify Me** reminders. Vyom adds the bubble-wrap sound and the AI label in
the TikTok app when Buffer pings him. Never ask questions; if something fails, skip that post and say
why in the summary.

## Fixed IDs
- Buffer organization: `6b0d423ba5daea04cad53bfc` ("My organization")
- Buffer TikTok channel: `6b0e15068541f09ecb00625a` (luvsic_tiktokshop)
- Repo: this repo (`vom00/bubble-pop-posts`). Kit scripts are in `kit/`, the post log is `log.csv`.

## Today's slots (US Central Time)
- Mon–Fri: 07:00, 17:00, 21:00
- Sat: 11:00, 13:30, 16:00
- Sun: 08:30, 12:00, 21:00

Skip any slot already in the past when you run, and any slot that already has a post in Buffer
(`list_posts` for the channel, status scheduled, dueAt today). Get the current time and UTC offset from
Buffer `get_account` (`currentTime`); never assume the offset (it changes with daylight saving).

## For each slot

1. **Pick a food** not already in `log.csv`, and not sharing the same main colors as the last 3 rows.
   Pick bright, colorful, layered or textured foods (rainbow cake, gummy bears, sushi, pizza slice with
   cheese pull, macarons, donut with sprinkles, candy, fruit tart, burger, ice cream cone, boba tea…).
   Rotate categories: desserts, candy, fast food, fruit, breakfast, drinks, snacks.
2. **Make the image with Canva** (`generate-image`, aspectRatio `PORTRAIT_9_16`). Prompt:
   `A photorealistic studio photo of [FOOD], completely wrapped in clear plastic bubble wrap. The bubble
   wrap has large, round, clearly visible air bubbles, glossy with bright white highlights, that slightly
   magnify the food underneath. The food fills most of the frame, centered. Plain seamless white background,
   soft studio lighting, sharp focus, rich saturated colors. No text, no words, no hands, no people.`
   Poll `get-generate-image-job` until SUCCESS (wait about 15 s between polls) and note the media id.
3. **Get it at full size:** `create-design` with format `TikTok Video`, `references: [media id]`, brief:
   "A vertical 9:16 TikTok slide that shows this photo large and centered on a plain white background.
   No text, no other elements." Poll `get-create-design-async-job`, then `export-design` as jpg
   (quality 90). Download the export URL with curl into a temp folder right away (it expires in hours).
   Look at the image (Read it). If it has text, hands, people, or the bubble wrap isn't clearly visible,
   regenerate once; if it still fails, skip the slot.
4. **Add the text** (exact style of the examples, rotate the variants below):
   `python3 kit/make_slides.py IMAGE OUTDIR "SLIDE 1" "SLIDE 2"` → `slide1.jpg`, `slide2.jpg`.
   Rename them `HHMM-food-name-1.jpg` and `HHMM-food-name-2.jpg` (lowercase, hyphens).
5. After all slots are made, **publish the images once**:
   `python3 kit/publish_media.py YYYY-MM-DD file1.jpg file2.jpg ...` — it prints one public URL per file.
6. **Queue each post in Buffer** with `create_post`:
   - `channelId` above, `schedulingType: "notification"`, `mode: "customScheduled"`,
     `dueAt` = the slot time today with the correct offset
   - `assets`: the slide 1 URL then the slide 2 URL, as images, with short altText
   - `text`: the caption (below)
   Check the result has no `error`. Buffer's free plan allows 10 scheduled posts at a time; if it refuses,
   stop and report it.
7. **Log it:** append one row per post to `log.csv`
   (`date,time_ct,pop_no,food,colors,angle,video_url,buffer_post_id`; put the slide 1 URL in `video_url`),
   then commit and push to `main` with
   `git -c push.negotiate=true push origin main`.

## Text variants (copy exactly, rotate so consecutive posts differ)
Slide 1:
- `which pop was the most\nsatisfying? 😌`
- `Which Pop Was the Most\nSatisfying??`
- `which bubble sounds\nthe best? 😌`

Slide 2:
- `Pause: Pop 💥\n\nComment: Weird Pop 💥\n\nShare: BIG Pop 💥💥\n\nFollow: LOUD Pop 💥💥`
- `Pause: Pop! 💥\n\nFollow: BIG POP 💥 💣\n\nComment: Weird Pop 😜💥\n\nShare: The Secret Pop 💥`
- `Pause: Pop 💥\n\nShare: BIG Pop 💥💥\n\nComment: Weird Pop 💥\n\nFollow: LOUD Pop 💥💥💥`

## Caption
`How does this even work? 🫧 Pop #[next number from log.csv]: [Food] #bubblewrap #asmr #satisfying #popping #aigenerated`
Vary the first sentence between: "How does this even work? 🫧", "how does the bubble wrap sound work??",
"pause it and listen 🫧", "every bubble sounds different 😳".

## Never
- Never post through a browser or TikTok's website, and never use `shareNow` or `automatic` scheduling.
- Never reuse an old image or post the same food twice.
- Never spend money: if Canva says the AI allowance is used up, stop and report it.

## Finish with a short summary
List each post (time, food, Buffer post id) and anything skipped and why.
