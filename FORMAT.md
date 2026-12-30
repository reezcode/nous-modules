# Module format reference

This document describes `module.toml` for HTTP modules. The file defines which API Nous reads, how often, and how the JSON response is shown.

- [Example](#example)
- [Fields](#fields)
- [Templates](#templates)

## Example

```toml
name = "Todo"
symbol = "checklist"
tint = "#E44332"
key = "API token"
key_help = "https://todo.example/settings/integrations"

[api]
base = "https://api.todo.example/v1"
headers = { Authorization = "Bearer {key}" }

[fetch]
path = "/tasks?filter=today"
every = 300
items = "results"

[view]
title = "Today"
subtitle = "{count} tasks"
link = "https://todo.example/today"

[view.row]
id = "{id}"
text = "{content}"
tag = "{priority|upper}"
tints = { P1 = "red", P2 = "orange" }
link = "{url}"
click = "Complete"

[[actions]]
name = "Complete"
method = "POST"
path = "/tasks/{id}/close"
```

## Fields

`name`, `api.base` and `fetch.path` are required. All other fields are optional. Unknown fields cause an error.

### Top level

| Field | Default | Description |
| --- | --- | --- |
| `name` | | Name of the module, up to 40 characters |
| `symbol` | `puzzlepiece.extension.fill` | Name of an [SF Symbol](https://developer.apple.com/sf-symbols/) |
| `tint` | `white` | A [color](#colors) |
| `priority` | `30` | Position relative to other activities, from 1 to 44. Higher values come first |
| `key` | none | Name of the key that the API requires, such as "API token". If set, Nous asks the user for the key |
| `key_help` | none | `https://` address of the page where users create the key. Required in the store if `key` is set |

### `[api]`

| Field | Default | Description |
| --- | --- | --- |
| `base` | | `https://` address of the API. All requests go to this address |
| `headers` | none | Headers sent with each request. Use `{key}` to insert the key |
| `key_param` | none | Name of the query parameter for the key, for APIs that do not accept it in a header |

### `[fetch]`

| Field | Default | Description |
| --- | --- | --- |
| `path` | | Path of the GET request. Must start with `/` |
| `every` | `300` | Seconds between requests, from 60 to 86400. Modules outside the store can use 30 |
| `items` | empty | Location of the rows in the response, such as `data.results`. Leave empty if the response is an array |

### `[view]`

| Field | Default | Description |
| --- | --- | --- |
| `title` | `{name}` | Title of the page |
| `subtitle` | empty | Text below the title |
| `value` | `{count}` | Short text shown next to the notch |
| `link` | none | `https://` address that the button in the title area opens |
| `show` | `"items"` | When the module is shown. See the following table |
| `max` | `30` | Maximum number of rows, up to 60 |
| `rows` | `4` | Number of rows shown before the list scrolls, up to 8 |
| `notify` | `false` | Shows an alert for each new row |

| Value of `show` | Next to the notch | Page in the open island |
| --- | --- | --- |
| `"items"` | If there are rows | If there are rows |
| `"always"` | Always | Always |
| `"open"` | Never | If there are rows. Use this value for news and other lists to browse |

### `[view.row]`

| Field | Default | Description |
| --- | --- | --- |
| `id` | `{id}` | Unique ID of the row. Used to detect new rows |
| `text` | `{title}` | Text of the row |
| `tag` | none | Short label at the end of the row |
| `tag_tint` | none | [Color](#colors) of all tags |
| `tints` | none | Colors by tag text, such as `{ P1 = "red" }` |
| `link` | none | `https://` address of the row |
| `click` | `"open"` | `"open"` opens the link. The name of an action runs that action |

### `[[actions]]`

Requests that the user can send from a row or from the page menu.

| Field | Default | Description |
| --- | --- | --- |
| `name` | | Name shown in the menu |
| `method` | `POST` | `GET`, `POST`, `PUT`, `PATCH` or `DELETE` |
| `path` | | Path of the request. Must start with `/` |
| `body` | none | JSON body, written as a TOML table. Text values can contain templates |
| `row` | `true` | `true` adds the action to each row. `false` adds it to the page menu |

### Colors

`white`, `gray`, `green`, `orange`, `red`, `blue`, `yellow`, `purple`, `pink`, `teal`, or a hexadecimal value such as `#E44332`.

## Templates

Text fields, links and paths can contain templates in braces.

| Template | Result |
| --- | --- |
| `{field}` | A field of the row. Outside `[view.row]` and row actions, a field of the response |
| `{a.b.0.c}` | A nested field or array element |
| `{$.field}` | A field of the response, from any location |
| `{count}` | The number of rows |
| `{name}` | The name of the module |
| `{key}` | The user's key. Available only in `api.headers` |
| `{{` and `}}` | Literal braces |

In a row, `{count}` and `{name}` return the row's own field if it has one with that name.

### Filters

To change a value, add a filter after a vertical bar, such as `{created_at|ago}`.

| Filter | Result |
| --- | --- |
| `last` | The part after the last `/` |
| `upper`, `lower` | The text in uppercase or lowercase |
| `len` | The length of a text or an array |
| `ago` | The time since an ISO 8601 date, such as `5m`, `3h` or `2d` |
| `until` | The time until an ISO 8601 date, in the same format |

### Restrictions

- Values that are inserted into a path are percent-encoded and cannot change the address.
- Links must use `https://`. In the store, the site name in a link cannot be a template.
- Text is reduced to one line and cut to a maximum length.
