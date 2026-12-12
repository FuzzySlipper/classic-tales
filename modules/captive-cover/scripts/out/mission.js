"use strict";
// Mission script for Signal Zero (captive-cover):
// - party.defeat hook: ABCC emergency chassis redeploy back at Shuttle Airlock Bay
// - campaign.event handler + real-time 1000ms timer: fusion core sabotage countdown
hook("party.defeat", (_query, state) => {
    const nextCount = state.redeploy_count + 1;
    set("redeploy_count", nextCount);
    say("ABCC EMERGENCY RECALL #" + nextCount + ": Fresh droid chassis bay deployed at Shuttle Airlock Bay.");
    return "captive-cover:airlock/bay";
});
on("campaign.event", (evt, state) => {
    if (evt.event === "captive-cover:plant_charge" && !state.core_armed) {
        set("core_armed", true);
        set("countdown_sec", 45);
        after(1000, "core_tick");
    }
    if (evt.event === "captive-cover:victory_extract") {
        set("core_armed", false);
        set("countdown_sec", 0);
    }
});
timer("core_tick", (state) => {
    if (!state.core_armed) {
        return;
    }
    const left = state.countdown_sec - 1;
    set("countdown_sec", left);
    if (left <= 0) {
        set("core_armed", false);
        op({ op: "set_variable", variable: "captive-cover:core_detonated", value: true });
        op({ op: "run_event", event: "captive-cover:core_detonate" });
        return;
    }
    if (left === 30 || left === 15 || left === 5) {
        say("ABCC WARNING: Core detonation in " + left + " seconds!");
    }
    after(1000, "core_tick");
});
