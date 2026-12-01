# engblogs
learn from your favorite tech companies

## what is this
you could use an RSS reader but what's the fun in that? I run an hourly job that reads engineering blogs and saves their links in supabase. there's a little list at [rsrch.space/engblogs](https://rsrch.space/engblogs) where you can browse and search them.

```mermaid
flowchart LR
    feeds[company blogs] --> collector[hourly job]
    collector --> db[supabase]
    db --> site[rsrch.space/engblogs]
```

## get the data
if you're interested in using this data for your own project, be my guest. just credit my github please :)

```sh
curl "$SUPABASE_URL/rest/v1/engblogs_article_links?select=title,link,published_at,company&order=published_at.desc.nullslast,id.desc&limit=100" \
  -H "apikey: $SUPABASE_PUBLISHABLE_KEY"
```

this will return some JSON. add `offset=100` to get the next batch.

## cron
it runs once per hour on my devbox, so my laptop doesn't need to be on. just links and dates now — no article scraping or AI summaries.

for my own reference:
```sh
systemctl --user status engblogs.timer
journalctl --user -u engblogs.service -n 30
```

[setup notes](docs/collector.md) if you want to run it yourself.

## contribute
please do! the website lives in [rsrch.space](https://github.com/ishan0102/rsrch.space); run `bun run dev` in its `client` folder. this repo has the feed collector in `scripts` and the [source list](sources.json), which you can repurpose for any blogs you want.

## blog links
| company | feed / blog |
| --- | --- |
| Airbnb | [https://airbnb.tech/feed/](https://airbnb.tech/feed/) |
| Allen AI | [https://allenai.org/rss.xml](https://allenai.org/rss.xml) |
| Anthropic | [https://www.anthropic.com/engineering](https://www.anthropic.com/engineering) |
| Apple ML | [https://machinelearning.apple.com/rss.xml](https://machinelearning.apple.com/rss.xml) |
| AWS ML | [https://aws.amazon.com/blogs/machine-learning/feed/](https://aws.amazon.com/blogs/machine-learning/feed/) |
| Berkeley AI | [https://bair.berkeley.edu/blog/feed.xml](https://bair.berkeley.edu/blog/feed.xml) |
| Chromium | [https://blog.chromium.org/feeds/posts/default](https://blog.chromium.org/feeds/posts/default) |
| ClickHouse | [https://clickhouse.com/rss.xml](https://clickhouse.com/rss.xml) |
| Cloudflare | [https://blog.cloudflare.com/rss/](https://blog.cloudflare.com/rss/) |
| Cursor | [https://cursor.com/blog](https://cursor.com/blog) |
| Databricks | [https://www.databricks.com/feed](https://www.databricks.com/feed) |
| Datadog | [https://www.datadoghq.com/blog/engineering/index.xml](https://www.datadoghq.com/blog/engineering/index.xml) |
| Dropbox | [https://dropbox.tech/feed](https://dropbox.tech/feed) |
| ElevenLabs | [https://elevenlabs.io/blog/rss.xml](https://elevenlabs.io/blog/rss.xml) |
| Fly.io | [https://fly.io/blog/feed.xml](https://fly.io/blog/feed.xml) |
| GitHub | [https://github.blog/engineering/feed/](https://github.blog/engineering/feed/) |
| Google AI | [https://blog.google/technology/ai/rss/](https://blog.google/technology/ai/rss/) |
| Google Cloud | [https://cloudblog.withgoogle.com/rss/](https://cloudblog.withgoogle.com/rss/) |
| Google DeepMind | [https://deepmind.google/blog/rss.xml](https://deepmind.google/blog/rss.xml) |
| Google Research | [https://research.google/blog/rss/](https://research.google/blog/rss/) |
| Hugging Face | [https://huggingface.co/blog/feed.xml](https://huggingface.co/blog/feed.xml) |
| Ink and Switch | [https://www.inkandswitch.com/index.xml](https://www.inkandswitch.com/index.xml) |
| Instacart | [https://tech.instacart.com/feed](https://tech.instacart.com/feed) |
| Jane Street | [https://blog.janestreet.com/feed.xml](https://blog.janestreet.com/feed.xml) |
| Lambda Labs | [https://lambdalabs.com/blog/rss.xml](https://lambdalabs.com/blog/rss.xml) |
| Linear | [https://linear.app/rss/now.xml](https://linear.app/rss/now.xml) |
| Lyft | [https://eng.lyft.com/feed](https://eng.lyft.com/feed) |
| Meta | [https://engineering.fb.com/feed/](https://engineering.fb.com/feed/) |
| Microsoft Research | [https://www.microsoft.com/en-us/research/feed/](https://www.microsoft.com/en-us/research/feed/) |
| Mistral AI | [https://mistral.ai/news/rss](https://mistral.ai/news/rss) |
| Modal | [https://modal.com/blog/atom.xml](https://modal.com/blog/atom.xml) |
| Modular AI | [https://www.modular.com/blog/rss.xml](https://www.modular.com/blog/rss.xml) |
| Netflix | [https://netflixtechblog.com/feed](https://netflixtechblog.com/feed) |
| NVIDIA Developer | [https://developer.nvidia.com/blog/feed/](https://developer.nvidia.com/blog/feed/) |
| OpenAI | [https://openai.com/news/rss.xml](https://openai.com/news/rss.xml) |
| Pinterest | [https://medium.com/feed/@Pinterest_Engineering](https://medium.com/feed/@Pinterest_Engineering) |
| Ramp | [https://engineering.ramp.com/feed.xml](https://engineering.ramp.com/feed.xml) |
| Replicate | [https://replicate.com/blog/rss](https://replicate.com/blog/rss) |
| Salesforce | [https://engineering.salesforce.com/feed/](https://engineering.salesforce.com/feed/) |
| Spotify | [https://engineering.atspotify.com/feed/](https://engineering.atspotify.com/feed/) |
| Stripe | [https://stripe.com/blog/feed.rss](https://stripe.com/blog/feed.rss) |
| Supabase | [https://supabase.com/rss.xml](https://supabase.com/rss.xml) |
| The New York Times | [http://open.blogs.nytimes.com/feed/](http://open.blogs.nytimes.com/feed/) |
| Thinking Machines | [https://thinkingmachines.ai/blog/](https://thinkingmachines.ai/blog/) |
| Together AI | [https://www.together.ai/blog/rss.xml](https://www.together.ai/blog/rss.xml) |
| Two Sigma | [https://www.twosigma.com/topic/engineering/feed/](https://www.twosigma.com/topic/engineering/feed/) |
| Vercel | [https://vercel.com/atom](https://vercel.com/atom) |
