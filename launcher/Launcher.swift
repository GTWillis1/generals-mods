// Mod launcher: tick the mods you want, press Play. Builds one merged mod file and starts the right copy of the game.
import SwiftUI
import AppKit

struct Mod: Identifiable {
    let id: String, name: String, summary: String, kind: String, icon: String, order: Int, portrait: NSImage?, environment: [String: String], requires: [String]
    let features: [(title: String, items: [String])]
}

struct Launch { let app: String, arguments: [String], environment: [String: String] }

func fail(_ text: String) -> NSError { NSError(domain: "Launcher", code: 1, userInfo: [NSLocalizedDescriptionKey: text]) }

enum Game {
    static let folder = Bundle.main.object(forInfoDictionaryKey: "ModsFolder") as? String ?? NSHomeDirectory() + "/Developer/generals-mods"
    static let normal = "/Applications/C&C GeneralsXZH.app", modded = "/Applications/C&C GeneralsXZH - Cheats.app"
    static let output = NSHomeDirectory() + "/Library/Application Support/Generals Mod Launcher/!Combined.big"

    static func loadMods() -> [Mod] {
        let names = (try? FileManager.default.contentsOfDirectory(atPath: folder)) ?? []
        return names.compactMap { name in
            guard let data = FileManager.default.contents(atPath: "\(folder)/\(name)/mod.json"),
                  let j = try? JSONSerialization.jsonObject(with: data) as? [String: Any], let title = j["name"] as? String else { return nil }
            let features = (j["features"] as? [[Any]] ?? []).compactMap { f -> (title: String, items: [String])? in
                guard f.count == 2, let t = f[0] as? String, let i = f[1] as? [String] else { return nil }; return (t, i) }
            let picture = (j["portrait"] as? String).flatMap { NSImage(contentsOfFile: "\(folder)/\(name)/\($0)") }
            return Mod(id: name, name: title, summary: j["summary"] as? String ?? "", kind: j["kind"] as? String ?? "tweak", icon: j["icon"] as? String ?? "puzzlepiece",
                       order: j["order"] as? Int ?? 99, portrait: picture, environment: j["environment"] as? [String: String] ?? [:], requires: j["requires"] as? [String] ?? [], features: features)
        }.sorted { ($0.order, $0.name) < ($1.order, $1.name) }
    }

    static var isRunning: Bool {
        let ids = [normal, modded].compactMap { Bundle(path: $0)?.bundleIdentifier }
        return NSWorkspace.shared.runningApplications.contains { ids.contains($0.bundleIdentifier ?? "") }
    }

    /// Merges the chosen mods and works out how to start the game. Slow the first time, so call it off the main thread.
    static func prepare(_ chosen: [Mod]) throws -> Launch {
        // the cheat panel and the game modes are part of the modded game itself, so there is nothing to merge for them
        let files = chosen.filter { ["tweak", "general", "campaign"].contains($0.kind) }, missions = chosen.filter { ["mission", "campaign"].contains($0.kind) }, cheats = chosen.contains { $0.kind == "engine" }
        // custom generals need the modded game for their portraits, and so the computer never picks them at random
        let app = chosen.contains { $0.kind != "tweak" } ? modded : normal
        guard FileManager.default.fileExists(atPath: app) else { throw fail("The game app is missing:\n\(app)") }
        var arguments: [String] = []
        let python = ["/opt/homebrew/bin/python3", "/usr/local/bin/python3", "/usr/bin/python3"].first(where: FileManager.default.isExecutableFile)
        if python == nil && !(files.isEmpty && missions.isEmpty) { throw fail("Python 3 is needed to merge mods, and it isn't installed.") }
        func combine(_ arguments: [String]) throws {
            guard let python else { return }
            let p = Process(), pipe = Pipe()
            p.executableURL = URL(fileURLWithPath: python); p.arguments = ["\(folder)/combine.py"] + arguments
            p.standardError = pipe; p.standardOutput = FileHandle.nullDevice
            try p.run(); let message = pipe.fileHandleForReading.readDataToEndOfFile(); p.waitUntilExit()
            guard p.terminationStatus == 0 else { throw fail("The mods couldn't be merged.\n\n" + String(decoding: message, as: UTF8.self).suffix(700)) }
        }
        try combine(["--missions"] + missions.map(\.id))   // also takes out missions that are no longer ticked
        if !files.isEmpty { try combine([output] + files.map(\.id)); arguments = ["-mod", output] }
        var environment = chosen.reduce(into: [String: String]()) { $0.merge($1.environment) { a, _ in a } }
        if app == modded && !cheats { environment["GX_HIDE_CHEATS"] = "1" }
        return Launch(app: app, arguments: arguments, environment: environment)
    }

    static func start(_ launch: Launch) async throws {
        let c = NSWorkspace.OpenConfiguration(); c.arguments = launch.arguments; c.environment = launch.environment
        // lets the automated tests start the game without a window
        let mine = ProcessInfo.processInfo.environment
        if mine["GX_SELFTEST"] != nil { c.arguments += ["-headless", "-noaudio", "-noFPSLimit"]; c.activates = false
            for (k, v) in mine where k.hasPrefix("GX_") || k.hasPrefix("CNC_") || k == "HOME" { c.environment[k] = v } }
        _ = try await NSWorkspace.shared.openApplication(at: URL(fileURLWithPath: launch.app), configuration: c)
    }
}

@MainActor final class Model: ObservableObject {
    let mods = Game.loadMods()
    @Published var chosen: Set<String> { didSet { UserDefaults.standard.set(Array(chosen), forKey: "chosen") } }
    @Published var open: String?
    @Published var busy = false
    @Published var problem: String?
    init() { chosen = Set(UserDefaults.standard.stringArray(forKey: "chosen") ?? []) }
    /// Ticking a mission ticks what it needs, and unticking something it needs unticks the mission.
    func set(_ mod: Mod, _ on: Bool) {
        chosen = on ? chosen.union([mod.id] + mod.requires) : chosen.subtracting([mod.id] + mods.filter { $0.requires.contains(mod.id) }.map(\.id))
    }
    var picked: [Mod] { mods.filter { chosen.contains($0.id) } }

    func play() {
        if Game.isRunning { problem = "The game is already running. Quit it first, then press Play."; return }
        busy = true; let picks = picked
        Task {
            do { let launch = try await Task.detached { try Game.prepare(picks) }.value; try await Game.start(launch); NSApp.terminate(nil) }
            catch { problem = error.localizedDescription }
            busy = false
        }
    }
}

struct Row: View {
    let mod: Mod; @ObservedObject var model: Model
    var on: Binding<Bool> { Binding(get: { model.chosen.contains(mod.id) }, set: { model.set(mod, $0) }) }
    var isOpen: Bool { model.open == mod.id }
    var body: some View {
        VStack(alignment: .leading, spacing: 10) {
            HStack(spacing: 12) {
                Toggle(mod.name, isOn: on).toggleStyle(.checkbox).labelsHidden()
                Group {
                    if let p = mod.portrait { Image(nsImage: p).resizable().scaledToFill() }
                    else { ZStack { Rectangle().fill(.quaternary); Image(systemName: mod.icon).font(.title2).foregroundStyle(.secondary) } }
                }.frame(width: 52, height: 52).clipShape(RoundedRectangle(cornerRadius: 6))
                VStack(alignment: .leading, spacing: 2) { Text(mod.name).font(.headline); Text(mod.summary).font(.subheadline).foregroundStyle(.secondary).fixedSize(horizontal: false, vertical: true) }
                Spacer(minLength: 8)
                Button(isOpen ? "Hide" : "Details") { model.open = isOpen ? nil : mod.id }.controlSize(.small).accessibilityLabel("\(isOpen ? "Hide" : "Show") details for \(mod.name)")
            }
            .contentShape(Rectangle()).onTapGesture { on.wrappedValue.toggle() }
            if isOpen {
                VStack(alignment: .leading, spacing: 8) {
                    ForEach(mod.features, id: \.title) { f in
                        VStack(alignment: .leading, spacing: 3) {
                            Text(f.title).font(.subheadline.bold())
                            ForEach(f.items, id: \.self) { item in
                                HStack(alignment: .firstTextBaseline, spacing: 6) { Text("•"); Text((try? AttributedString(markdown: item)) ?? AttributedString(item)).fixedSize(horizontal: false, vertical: true) }.font(.callout)
                            }
                        }
                    }
                }.padding(.leading, 92).padding(.bottom, 4)
            }
        }.padding(.vertical, 8).padding(.horizontal, 16)
    }
}

struct Main: View {
    @ObservedObject var model: Model
    var status: String { model.busy ? "Getting your mods ready…" : model.picked.isEmpty ? "No mods selected" : model.picked.count == 1 ? "1 mod selected" : "\(model.picked.count) mods selected" }
    var body: some View {
        VStack(spacing: 0) {
            if model.mods.isEmpty { Text("No mods found in \(Game.folder)").foregroundStyle(.secondary).frame(maxWidth: .infinity, maxHeight: .infinity) }
            else { ScrollView { VStack(spacing: 0) { ForEach(model.mods) { m in Row(mod: m, model: model); if m.id != model.mods.last?.id { Divider().padding(.leading, 16) } } }.padding(.vertical, 6) } }
            Divider()
            HStack(spacing: 12) {
                Button(model.picked.count == model.mods.count ? "Select None" : "Select All") { model.chosen = model.picked.count == model.mods.count ? [] : Set(model.mods.map(\.id)) }
                Spacer()
                if model.busy { ProgressView().controlSize(.small) }
                Text(status).foregroundStyle(.secondary)
                Button("Play") { model.play() }.keyboardShortcut(.defaultAction).controlSize(.large)
            }.padding(16)
        }
        .disabled(model.busy).frame(minWidth: 520, minHeight: 400)
        .alert("Couldn't start the game", isPresented: Binding(get: { model.problem != nil }, set: { if !$0 { model.problem = nil } })) { Button("OK") {} } message: { Text(model.problem ?? "") }
    }
}

@MainActor final class Delegate: NSObject, NSApplicationDelegate {
    var window: NSWindow!
    func applicationDidFinishLaunching(_ n: Notification) {
        let args = CommandLine.arguments, model = Model()
        window = NSWindow(contentRect: NSRect(x: 0, y: 0, width: 580, height: 740), styleMask: [.titled, .closable, .miniaturizable, .resizable], backing: .buffered, defer: false)
        window.title = "Generals Mod Launcher"; window.contentView = NSHostingView(rootView: Main(model: model)); window.center(); window.isReleasedWhenClosed = false
        if let i = args.firstIndex(of: "--snapshot"), args.count > i + 1 {   // draws the window to a file, for checking the layout
            if args.count > i + 2 { model.open = args[i + 2] }
            window.setContentSize(NSSize(width: 580, height: args.count > i + 2 ? 900 : 740)); window.orderBack(nil)
            DispatchQueue.main.asyncAfter(deadline: .now() + 1) { let v = self.window.contentView!, r = v.bitmapImageRepForCachingDisplay(in: v.bounds)!; v.cacheDisplay(in: v.bounds, to: r); try? r.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: args[i + 1])); exit(0) }
            return
        }
        let menu = NSMenu(), item = NSMenuItem(), sub = NSMenu(); menu.addItem(item); item.submenu = sub
        sub.addItem(withTitle: "Quit Generals Mod Launcher", action: #selector(NSApplication.terminate(_:)), keyEquivalent: "q"); NSApp.mainMenu = menu
        window.makeKeyAndOrderFront(nil); NSApp.activate(ignoringOtherApps: true)
    }
    func applicationShouldTerminateAfterLastWindowClosed(_ s: NSApplication) -> Bool { true }
}

@main struct Entry {
    @MainActor static func main() async {
        let args = CommandLine.arguments
        if let i = args.firstIndex(of: "--play") ?? args.firstIndex(of: "--dry-run") {   // no window: play the named mods, or just say what would run
            let mods = Game.loadMods(), asked = Set(args[(i + 1)...]), names = asked.union(mods.filter { asked.contains($0.id) }.flatMap(\.requires)), picks = mods.filter { names.contains($0.id) }
            do { let l = try Game.prepare(picks); print(l.app, l.arguments, l.environment); if args[i] == "--play" { try await Game.start(l) } } catch { print("problem:", error.localizedDescription); exit(1) }
            exit(0)
        }
        let app = NSApplication.shared, delegate = Delegate(); app.delegate = delegate; app.setActivationPolicy(.regular); app.run(); withExtendedLifetime(delegate) {}
    }
}
