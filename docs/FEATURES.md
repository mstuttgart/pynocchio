# Reading comics

Use **Open** (Ctrl+O) to replace the comic in the current window or
**New Window** (Ctrl+N) to start another. Opening multiple files from
the file manager reuses empty windows first, then creates one window
per remaining file. Canceling or failing to open a comic keeps the
previous page visible.

## Navigation

| Action | Shortcut |
| --- | --- |
| Previous or next page | Left or Right, Shift+Space or Space |
| First or last page | Home or End |
| Enter a page number | Ctrl+G |
| Toggle fullscreen | F11 |
| Show shortcuts | Ctrl+? |
| Close window or quit Gibi | Ctrl+W or Ctrl+Q |

Select the page counter to jump to a page. The main menu lets you fit
the page to the window, width or height while preserving its proportions.

In fullscreen, move the pointer to the top edge to reveal the header.
Touch the page to show the controls and keep them visible after you lift
your finger. Move the mouse to restore automatic hiding.
Escape leaves fullscreen once menus and dialogs are closed.

## File limitations

See [supported comics](../README.md#supported-comics). Pages appear in
natural filename order, so page 2 comes before page 10.

- CBR supports stored and individually compressed pages. Duplicate or
  conflicting names can cause repeated pages or read failures. Pattern
  characters in compressed names such as `page[2].jpg` can select the
  wrong page or prevent it from loading.
- CB7 requires unique file names. Some pages cannot be read if the
  extraction library changes their names.

Gibi reads pages on demand. Large archives and highly compressed pages
can temporarily pause the interface or use substantial memory.
