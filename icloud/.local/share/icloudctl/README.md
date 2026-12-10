# icloudctl

Keeps iCloud Drive from filling the disk with downloads nobody asked for, and cleans up when it happens anyway. macOS only; `icloudctl help` lists the commands.

## How downloads run away

- **Reading a cloud-only file downloads it.** Any program that reads many files does so: a file manager's previews (yazi), `rg`, indexers, scripts. Listing a folder and `stat` don't.
- **Moving or copying a folder into another app's iCloud folder** (Surge's, say) makes Finder download all of it first. Each app's iCloud folder is a separate container, and iCloud can't move files between containers on its servers. That is how `~/Documents/Fau/Movies`, 397 files and 268 GB, started downloading on 2026-10-31.
- **The downloads are jobs in fileproviderd's queue.** Deleting the copy, killing the daemons, evicting the files and even rebooting all leave them there, so they start again.
- **cloudd allocates each download's full size up front**, in `~/Library/Caches/CloudKit/com.apple.bird/<account>/MMCS/tmpm-*`, so a batch of them takes tens of GB in seconds.

## When the disk is filling up

```sh
icloudctl pause    # stops it now
icloudctl status   # what's queued, by folder
icloudctl cancel   # cancels the queue, frees the temp files, and lets sync run again
```

The watchdog (`icloudctl install`) pauses sync by itself with more than 20 GB in flight, or with less than 10 GB free while 1 GB or more is in flight, and sends a notification. After `icloudctl resume`, it allows any amount in flight for an hour, but still steps in when free space runs low. `ICLOUDCTL_MAX_INFLIGHT_GB` and `ICLOUDCTL_MIN_FREE_GB` change the limits.

## Keeping programs from downloading

- **yazi**: its `icloud` plugin (in the yazi config) gives cloud-only files the mime `cloud/only`. No preloader, previewer or `file(1)` reads them then; the preview says the file is in iCloud only, and opening it downloads it, with its default app or with `$EDITOR` from the `O` menu.
- **Anything else, as a fallback**: `icloudctl offline <cmd>` runs a command with macOS's dataless-file policy turned off for it (`setiopolicy_np` with `IOPOL_TYPE_VFS_MATERIALIZE_DATALESS_FILES`). Reading a cloud-only file then fails with EDEADLK, "Resource deadlock avoided", instead of downloading it. Listing and `stat` still work, and every command it starts inherits the setting, so use it for a one-off, such as `icloudctl offline rg TODO ~/Documents`; `icloudctl online <cmd>` turns downloading back on for one command inside it.

## How `cancel` works

1. `fileproviderctl dump -l` lists the queue as `materialize(docID(<id>)) why:<reasons>` jobs. Those with `pinned` in their reasons keep Keep Downloaded folders downloaded, and `cancel` leaves them alone.
2. Spotlight maps each document ID to its path: `mdfind 'kMDItemDocumentIdentifier == <id>'`.
3. The helper subscribes to the download progress in those files' folders and cancels each download as it starts, as Finder's ✕ does. That is the only thing found that removes a job from the queue. A folder's subscription sees only the files directly in it.
4. `cancel` deletes the temp files and kills bird and cloudd, which frees the space. launchd starts them again, the queued downloads start, and the helper cancels them.

## Files

- `~/.local/bin/icloudctl`: the command
- `helper.swift`: the parts that need Apple's APIs, built into `~/.cache/icloudctl/helper` on first use, with the Command Line Tools
- `~/Library/LaunchAgents/com.phoenix.icloudctl.plist`: the watchdog, written by `icloudctl install`; it logs to `~/Library/Logs/icloudctl.log`
