// The parts of `icloudctl` that need Apple's APIs; exits non-zero on bad usage or a failed step.
//   policy off|on <command>...    run <command> unable (off) or able (on) to download cloud-only files,
//                                 a setting its child processes inherit
//   evict <path>...               remove the local copies of iCloud files, recursing into folders
//   cancel <seconds> <folder>...  for <seconds>, cancel each download the system reports for a file directly in
//                                 one of these folders, printing that folder per cancelled download
import Foundation

func fail(_ message: String, code: Int32 = 2) -> Never {
  FileHandle.standardError.write(Data("icloudctl: \(message)\n".utf8))
  exit(code)
}

/// Set this process's dataless-file policy, which `exec` keeps and child processes inherit, then become `command`.
/// With it off, reading a cloud-only file fails with EDEADLK instead of downloading it; `stat` and listing still work.
func run(offline: Bool, _ command: [String]) -> Never {
  let policy = offline ? IOPOL_MATERIALIZE_DATALESS_FILES_OFF : IOPOL_MATERIALIZE_DATALESS_FILES_ON
  if setiopolicy_np(IOPOL_TYPE_VFS_MATERIALIZE_DATALESS_FILES, IOPOL_SCOPE_PROCESS, policy) != 0 {
    fail("setiopolicy_np: \(String(cString: strerror(errno)))", code: 1)
  }
  execvp(command[0], command.map { strdup($0) } + [nil])
  fail("\(command[0]): \(String(cString: strerror(errno)))", code: 127)
}

/// Evict every downloaded iCloud file at or under `paths`, then print how many and how much space that freed.
/// Returns 1 if any eviction failed, as it does for a file with changes that aren't uploaded yet.
func evict(_ paths: [String]) -> Int32 {
  let keys: Set<URLResourceKey> = [.isRegularFileKey, .ubiquitousItemDownloadingStatusKey, .totalFileAllocatedSizeKey]
  var evicted = 0, failed = 0, bytes = 0
  for path in paths {
    let root = URL(fileURLWithPath: path)
    let below = FileManager.default.enumerator(at: root, includingPropertiesForKeys: Array(keys))?.compactMap { $0 as? URL } ?? []
    for url in [root] + below {
      // NOTE: The status is nil outside iCloud, and `.notDownloaded` for a file that is already cloud-only.
      guard let values = try? url.resourceValues(forKeys: keys), values.isRegularFile == true,
            let status = values.ubiquitousItemDownloadingStatus, status != .notDownloaded else { continue }
      do {
        try FileManager.default.evictUbiquitousItem(at: url)
        evicted += 1
        bytes += values.totalFileAllocatedSize ?? 0
      } catch {
        failed += 1
        FileHandle.standardError.write(Data("icloudctl: \(url.path): \(error.localizedDescription)\n".utf8))
      }
    }
  }
  let freed = ByteCountFormatter.string(fromByteCount: Int64(bytes), countStyle: .file)
  print("Evicted \(evicted) file\(evicted == 1 ? "" : "s"), \(freed)" + (failed > 0 ? "; \(failed) failed" : "") + ".")
  return failed > 0 ? 1 : 0
}

/// For `seconds`, cancel each download progress the system publishes for a file directly in one of `folders`.
/// This is the ✕ on Finder's download progress, and it also drops the download from fileproviderd's queue.
/// NOTE: A folder's subscription sees only the files directly in it, not those in its subfolders.
func cancel(seconds: Double, _ folders: [String]) -> Never {
  setvbuf(stdout, nil, _IOLBF, 0)  // NOTE: line-buffered, so `icloudctl` can count the lines while this runs
  let tokens = folders.map { folder in
    Progress.addSubscriber(forFileURL: URL(fileURLWithPath: folder)) { progress in
      if progress.isCancellable {
        progress.cancel()
        print(folder)
      }
      return nil
    }
  }
  RunLoop.main.run(until: Date(timeIntervalSinceNow: seconds))
  tokens.forEach(Progress.removeSubscriber)
  exit(0)
}

let args = Array(CommandLine.arguments.dropFirst())
switch args.first {
case "policy" where args.count >= 3 && ["off", "on"].contains(args[1]):
  run(offline: args[1] == "off", Array(args[2...]))
case "evict" where args.count >= 2:
  exit(evict(Array(args[1...])))
case "cancel" where args.count >= 3:
  guard let seconds = Double(args[1]) else { fail("cancel: <seconds> must be a number") }
  cancel(seconds: seconds, Array(args[2...]))
default:
  fail("usage: helper policy off|on <command>... | evict <path>... | cancel <seconds> <folder>...")
}
