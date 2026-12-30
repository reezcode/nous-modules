# Nous modules

This repository contains the modules in the Nous Store. [Nous](https://github.com/reezcode/nous-releases) is a Dynamic Island for the MacBook notch. A module reads the API of an app or site and shows the result on a page in the island.

To install a module, open Nous and choose **Nous Store…** from the menu bar. You do not need to download anything from this repository.

## Available modules

| Module | Shows | Key required |
| --- | --- | --- |
| [Earthquakes](modules/earthquakes) | Earthquakes of magnitude 4.5 and above in the past day, from the USGS | No |
| [GitHub](modules/github) | Pull requests waiting for your review | Yes |
| [GitHub Status](modules/github-status) | Open incidents at GitHub. Hidden when there are none | No |
| [Hacker News](modules/hacker-news) | The front page | No |
| [Lobsters](modules/lobsters) | The hottest stories on lobste.rs | No |
| [Rocket Launches](modules/rocket-launches) | Upcoming launches | No |

## Add a module

A module consists of three text files and contains no code.

1. Fork this repository.
2. Create the folder `modules/<id>`. The ID can contain lowercase letters, digits, `-` and `_`, up to 32 characters.
3. Add these files to the folder:

   | File | Contents |
   | --- | --- |
   | `module.toml` | The API to read and how to show the response. See the [format reference](FORMAT.md) |
   | `store.toml` | The information shown in the store. See [`store.toml`](#storetoml) |
   | `sample.json` | A sample API response. See [`sample.json`](#samplejson) |

4. Test the module in Nous. Copy the folder to `~/Library/Application Support/Nous/modules/`, and choose **Modules > Reload Modules** from the menu bar.
5. Run the checks. They require Python 3.11 or later and no other packages:

   ```sh
   python3 tools/check.py
   ```

6. Open a pull request.

### `store.toml`

```toml
line = "Pull requests waiting for your review."
author = "your-github-name"
version = 1
nous = "0.1.0"
```

| Field | Description |
| --- | --- |
| `line` | Description of the module, up to 80 characters |
| `author` | Your GitHub user name |
| `version` | Whole number, starting at 1 |
| `nous` | The earliest version of Nous that the module works with |

### `sample.json`

The store uses this file to preview the module before it is installed.

- Use the same structure as the API response, with 1 to 6 rows.
- Include only the fields that the module uses.
- Use made-up data. Do not include personal data or keys.
- For times, you can use an offset from the current time, such as `"-5m"`, `"+3h"` or `"+2d"`.

## Update a module

Change the files, increase `version` in `store.toml`, and open a pull request.

## Requirements for modules

- The module uses a public API over HTTPS and reads only the data that it describes.
- The refresh interval (`every`) is within the limits of the API.
- If the module requires a key, `key_help` links to the page where users create it. Request the minimum access, and read-only access where possible.
- The module is useful to other users, and its name does not suggest that it is official.
- The module does not run programs. Nous supports script modules (`run`), but the store does not accept them.

By opening a pull request, you agree to publish your contribution under the [MIT License](LICENSE).

## How modules are published

When a pull request is merged, a workflow combines all modules into a signed index and publishes it on GitHub Pages. Nous downloads the index once a day and when the store opens, and rejects it if the signature is not valid.

| Change | What happens on installed copies |
| --- | --- |
| Text or appearance | The update installs automatically |
| API address, how the key is sent, actions, or sites that open | The update waits for the user's approval. The installed version keeps working |
| The module is listed in [`blocked.toml`](blocked.toml) | Nous turns the module off |

Modules that a user has edited are not updated.

## Report a problem

- **Security problem:** use **Security > Report a vulnerability**. Do not open a public issue.
- **Other problems:** open an issue.
