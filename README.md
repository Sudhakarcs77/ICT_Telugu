# BiasTrack — Multi-Asset Trading Bias Tracker (GitHub Pages)

A clean, distraction-free trading bias tracker hosted free on **GitHub Pages** with an automated **4-hour GitHub Action** that updates `data/latest_bias.json` at `00:00, 04:00, 08:00, 12:00, 16:00, 20:00 UTC`.

## 5-Minute Setup

1. **Create a GitHub repository** (e.g., `biastrack`, public is free for GitHub Pages).
2. **Upload all files from this zip** into the root of the repo (make sure the hidden `.github/workflows/update-bias.yml` folder is included).
3. **Enable GitHub Pages:** Go to **Settings → Pages → Source: Deploy from a branch → `main` / `/ (root)` → Save**.
4. *(Optional — for live Forex, Metals & Indices 4H candles)* Add a free **Twelve Data** API key:
   - Go to **Settings → Secrets and variables → Actions → New repository secret**
   - Name: `TWELVE_DATA_API_KEY`
   - Value: your API key
   - Without this key, the workflow still automatically updates **BTC/USD, ETH/USD, and SOL/USD** via CoinGecko's free public API.
5. **Test it immediately:** Open the **Actions** tab → **Update 4H Bias Snapshot** → **Run workflow**.

Your live site will be available at `https://<your-username>.github.io/<repo-name>/`.
