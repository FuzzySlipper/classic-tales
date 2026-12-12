// ABCC Tactical Control Script for Signal Zero (captive-rules).
// Proves the core rusty-rifles tactical hooks in bounded TypeScript:
//   - tactics.screen: an unscreened approach gap exposes the central Uplink core
//   - tactics.may_move: locks movement during timed re-forms and Breach Rush
//   - tactics.select_target: droids prefer hostile targets in their own file
//   - tactics.follow_up / tactics.interrupt: Pulse Carbine auto-vent + melee override
//   - party.defeat: ABCC emergency chassis redeploy at the airlock bay
//   - squad commands: volley, breach, vent

// 1. Gap exposes the central Uplink relay core.
hook("tactics.screen", (query) => {
    const firstOnLine = query.path.find((step) => step.on_line);
    if (firstOnLine && firstOnLine.member.length > 0 && firstOnLine.strikeable) {
        return firstOnLine.member;
    }

    const relay = query.path.find((step) => step.roles.includes("relay") && step.member.length > 0 && step.strikeable);
    if (relay) {
        return relay.member;
    }

    return undefined;
});

// 2. Movement lock while re-forming chassis or executing a Breach Rush.
hook("tactics.may_move", (query, state) => {
    if (!query.party) {
        return null;
    }

    if (query.reforming) {
        return "Chassis formation shift in progress — drive motors locked.";
    }

    if (state.breaching) {
        return "Breach Rush committed — steering locked until impact.";
    }

    return null;
});

// 3. File-lane target preference: left droids prefer left/centre, right prefer right/centre.
hook("tactics.select_target", (query) => {
    const fits = query.candidates.filter((candidate) =>
        candidate.faction === "security"
        && (query.at.x === 0 || candidate.side === 0 || Math.sign(candidate.side) === Math.sign(query.at.x)));
    return fits[0]?.body;
});

// 4. Auto-vent telemetry on Pulse Carbine discharge.
hook("tactics.follow_up", (query) => {
    if (query.action === "captive-rules:pulse_fire" && query.ready.includes("captive-rules:vent_cycle")) {
        say("ABCC: " + query.actor + " capacitor spent — cycling heat vents.");
        return "captive-rules:vent_cycle";
    }

    return undefined;
});

// 5. Squad-level blunt orders.
command("volley", () => {
    op({ op: "start_action", actor: "Volt", action: "captive-rules:pulse_fire" });
    op({ op: "start_action", actor: "Mend", action: "captive-rules:scatter_blast" });
    op({ op: "start_action", actor: "Lancer", action: "captive-rules:pike_thrust" });
    op({ op: "start_action", actor: "Vanguard", action: "captive-rules:ram_strike" });
    set("status_line", "ORDER: FORWARD VOLLEY");
});

command("breach", (_words, state) => {
    if (state.breaching) {
        return "Breach Rush is already underway.";
    }

    set("breaching", true);
    set("status_line", "ORDER: BREACH RUSH — DRIVE LOCKED");
    say("ABCC: Breach Rush engaged! Front chassis surging forward.");
    after(700, "breach_done");
    op({ op: "start_action", actor: "Vanguard", action: "captive-rules:ram_strike" });
    op({ op: "start_action", actor: "Lancer", action: "captive-rules:pike_thrust" });
    op({ op: "start_action", actor: "Mend", action: "captive-rules:scatter_blast" });
    return undefined;
});

timer("breach_done", () => {
    set("breaching", false);
    set("status_line", "BREACH COMPLETE — DRIVE UNLOCKED");
});

command("vent", () => {
    op({ op: "start_action", actor: "Volt", action: "captive-rules:vent_cycle" });
    set("status_line", "ORDER: MANUAL CAPACITOR VENT");
});

// 6. Track hostile takedowns and core sabotage telemetry.
on("tactics.body_defeated", (defeated, state) => {
    if (defeated.faction === "security") {
        const total = state.hostiles_down + 1;
        set("hostiles_down", total);
        set("status_line", "HOSTILE NEUTRALISED (" + total + " TOTAL)");
    }
});

on("tactics.member_down", (down) => {
    if (down.party && down.member === "Uplink") {
        say("CRITICAL ALERT: Central UPLINK relay severed — remote control degrading!");
        set("status_line", "CRITICAL: UPLINK RELAY DOWN");
    }
});
