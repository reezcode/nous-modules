# `module.toml`

It says which API to read, how often, and how the JSON answer becomes rows:

```toml
name = "Todo"                       # its page and its menu entry
symbol = "checklist"                # an SF Symbol
tint = "#E44332"                    # or green, orange, red, blue, yellow, purple, pink, teal, gray, white
key = "API token"                   # what its key is called there; leave out if it needs none
key_help = "https://todo.example/settings/integrations"

[api]
base = "https://api.todo.example/v1"     # every request goes here, and nowhere else
headers = { Authorization = "Bearer {key}" }
# key_param = "api_key"                  # for APIs that want the key in the query string

[fetch]
path = "/tasks?filter=today"        # GET
every = 300                         # seconds (60 at least in the store)
items = "results"                   # where the rows are in the answer ("" = the answer is the list)

[view]
title = "Today"
subtitle = "{count} tasks"
value = "{count}"                   # beside the notch
link = "https://todo.example/today" # the button at the top
show = "items"                      # see below
max = 20                            # rows kept
rows = 4                            # rows at once before the list scrolls
notify = false                      # an alert for each new row

[view.row]
id = "{id}"
text = "{content}"
tag = "{priority|upper}"
tints = { P1 = "red", P2 = "orange" }   # or tag_tint = "blue" for all
link = "{url}"
click = "Complete"                  # "open" (the link) or an action's name

[[actions]]                         # requests a row can send back (its menu, or a click)
name = "Complete"
method = "POST"                     # GET, POST, PUT, PATCH, DELETE
path = "/tasks/{id}/close"
# body = { note = "done from Nous" }  # JSON; its text values are templates
# row = false                       # in the view's menu instead of each row's
```

`api.base`, `fetch.path` and `name` are needed. The rest can be left out.

## When it shows

| `show` | The module's page is there |
| --- | --- |
| `"items"` | while there are rows, also beside the notch (the default) |
| `"always"` | always, also beside the notch |
| `"open"` | only in the open island, to swipe to. It never takes the place beside the notch. Best for news and lists to browse |

## Templates

- `{field}` reads the row's item, or the whole answer outside rows.
- `{a.b.0.c}` follows objects and arrays, and `{$.total_count}` always reads the whole answer.
- `{count}` is the number of rows and `{name}` is the module's name. In a row, the item's own `count` or `name` comes first, if it has one.
- `{key}` is the person's key. It works in `api.headers` and nowhere else.
- `{{` and `}}` are plain braces.

Filters go after a `|`:

| Filter | Gives |
| --- | --- |
| `last` | the part after the last `/` |
| `upper`, `lower` | another case |
| `len` | a length |
| `ago` | how long ago an ISO time was: `5m`, `3h`, `2d` |
| `until` | how long until an ISO time: `5m`, `3h`, `2d` |

Values put into a `path` are percent-encoded, so they can't lead to another address. Only `https://` links open.
