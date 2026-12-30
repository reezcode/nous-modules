# Nous modules

The modules in the **Nous Store**. [Nous](https://github.com/reezcode/nous-releases) is a Dynamic Island for the Mac's notch. A module reads one app or site through its API and gives it a page in the island.

You don't need this repository to use them: in Nous, open the menu bar item and choose **Nous Store…**

| Module | Shows | Key |
| --- | --- | --- |
| [GitHub](modules/github) | Pull requests waiting for your review | yes |
| [GitHub Status](modules/github-status) | Open incidents at GitHub, only while there are any | no |
| [Hacker News](modules/hacker-news) | The front page | no |
| [Lobsters](modules/lobsters) | What's hot on lobste.rs | no |
| [Earthquakes](modules/earthquakes) | The day's larger earthquakes, from the USGS | no |
| [Rocket Launches](modules/rocket-launches) | The next launches | no |

## Add one

A module is a text file. There is no code in it.

1. Fork this repository and make a folder in `modules/`. Its name is the module's id: lowercase letters, digits, `-` and `_`.
2. Put three files in it:
   - **`module.toml`** says which API to read and how the answer becomes rows. [FORMAT.md](FORMAT.md) explains it.
   - **`store.toml`** is its card in the store:

     ```toml
     line = "Pull requests waiting for your review."   # one line, 80 characters at most
     author = "your-github-name"
     version = 1
     nous = "0.1.0"                                    # the oldest Nous it works with
     ```

   - **`sample.json`** is an answer from the API with 1 to 6 made-up rows, and only the fields the module uses. The store shows it in the notch before anyone installs the module. Never put your own data in it. A time can be counted from now, so that it doesn't grow old: `"-5m"`, `"+3h"`, `"+2d"`.
3. Try it in Nous: copy the folder to `~/Library/Application Support/Nous/modules/`, then choose **Modules › Reload Modules** in the menu bar.
4. Check it: `python3 tools/check.py` (Python 3.11 or later, nothing to install).
5. Open a pull request.

To change a module, do the same and raise `version` in its `store.toml`.

### What is accepted

- It reads a public API over HTTPS, and only what it says it reads.
- It needs no more rights than it uses. If people have to make a key, `key_help` leads to the page where they do, and a read-only key is enough unless the module changes things.
- Its `every` respects the API's limits.
- It is useful to more people than its author, and its name doesn't pretend to be official.
- Modules that run a program (`run = …`) aren't accepted. They work in Nous, but only from your own Mac.

By opening a pull request you agree that your module is under this repository's [MIT license](LICENSE).

## How it reaches people

When a pull request is merged, a workflow puts every module into one file, signs it, and publishes it. Nous reads that file once a day and when the store opens. It takes the file only if the signature is right.

- **Updates to wording and looks** install by themselves.
- **Updates that may do more wait for a yes.** A different API address, another way of sending the key, a new action or a link to another site is shown to the person first. Until they agree, the version they have keeps working.
- **A module someone edited by hand** is theirs, and is never overwritten.
- **A bad module is turned off** everywhere by listing it in [`blocked.toml`](blocked.toml).

## Report a problem

If a module does something it shouldn't, use **Security › Report a vulnerability** so that it can be blocked before it is widely known. For anything else, open an issue.
