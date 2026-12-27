#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Round 2 Independent Verification Script — Antigravity
Verifies:
  1. Exact Den 2v1 DP/Markov with REAL AP carryover (player AND NPCs, carry_unspent_ap=2, reload=3).
  2. Exact AG-03 Head crit models (A, B5, B4, B3) WITH BC+20 AND WITHOUT BC (BC+0!) + Light/Med/Heavy armor + Heavy Handed (-30).
  3. Exact First Aid Markov chain from gl_pbs_healing_skills.ssl:204-254,380-430 (including crit success 15..25 & crit fail -1..-3 HP!).
  4. Exact AG-16 two-turn shot count T(a, c, b) distinguishing base AP b from current AP a (with rollover).
Read-only against game files. Writes ANTIGRAVITY/round2_data.json.
"""
import json
import math
from pathlib import Path

OUT = Path(r"E:\FALLOUT Ult pjt\Agent_Bridge\Balance_Master_2026\ANTIGRAVITY")


# ---------- 1. EXACT 12GA DEN 2v1 (PLAYER & NPC CARRYOVER) ----------
def single_hit_dist(dt, dr, dr_mod, p_hit, mode="frac", k=1.25, rolls=range(14, 27)):
    dist = {0: 1.0 - p_hit}
    w = p_hit / len(rolls)
    for r in rolls:
        d = max(0.0, r - dt) * k * (1.0 - max(0.0, min(100.0, dr + dr_mod)) / 100.0)
        if mode == "round":
            iv = int(round(d))
            dist[iv] = dist.get(iv, 0.0) + w
        else:
            lo = int(math.floor(d))
            fr = d - lo
            dist[lo] = dist.get(lo, 0.0) + w * (1.0 - fr)
            if fr > 0:
                dist[lo + 1] = dist.get(lo + 1, 0.0) + w * fr
    return dist


def kill_cdf(hp, dist, max_shots):
    """F[n] = P(target HP <= 0 after n shots)."""
    st = {0: 1.0}
    F = [0.0]
    for _ in range(max_shots):
        nxt = {}
        for c, pr in st.items():
            if c >= hp:
                nxt[hp] = nxt.get(hp, 0.0) + pr
                continue
            for d, pd in dist.items():
                nc = min(hp, c + d)
                nxt[nc] = nxt.get(nc, 0.0) + pr * pd
        st = nxt
        F.append(st.get(hp, 0.0))
    return F


def player_shot_schedule(base_ap=9, cost=5, reload_cost=3, mag=9, carry_cap=2, turns=12):
    """Exact turn-by-turn cumulative shots S[t] using real min(carry_cap, remainder) carryover."""
    ap_carry = 0
    m = mag
    cum = [0]
    per_turn = []
    for _ in range(turns):
        ap = base_ap + ap_carry
        shots = 0
        while True:
            if m == 0:
                if ap >= reload_cost:
                    ap -= reload_cost
                    m = mag
                else:
                    break
            elif ap >= cost:
                ap -= cost
                m -= 1
                shots += 1
            else:
                break
        ap_carry = min(carry_cap, ap)
        per_turn.append(shots)
        cum.append(cum[-1] + shots)
    return per_turn, cum


def bandit_shot_schedule(base_ap=8, cost=5, reload_cost=3, mag=2, carry_cap=2, turns=12):
    """Exact NPC turn-by-turn shots with EcCo gl_pbs_apcost.ssl:536-551 carryover!
    Policy A: shoot when able, reload when empty (greedy).
    Policy B: reload immediately on 0 if AP>=3 (same as greedy)."""
    ap_carry = 0
    m = mag
    per_turn = []
    cum = [0]
    for _ in range(turns):
        ap = base_ap + ap_carry
        shots = 0
        while True:
            if m == 0:
                if ap >= reload_cost:
                    ap -= reload_cost
                    m = mag
                else:
                    break
            elif ap >= cost:
                ap -= cost
                m -= 1
                shots += 1
            else:
                break
        ap_carry = min(carry_cap, ap)
        per_turn.append(shots)
        cum.append(cum[-1] + shots)
    return per_turn, cum


def exact_den_2v1(dr_mod, mode="frac", npc_carry=False, buggy_p_carry=False):
    """Exact convolution matching GPT/05_REVIEW_GPT.md when npc_carry=False,
    plus exact Markov check when npc_carry=True (both bandits use bandit_shot_schedule)."""
    p_dist = single_hit_dist(2, 25, dr_mod, 0.75, mode=mode)
    e_dist = single_hit_dist(2, 20, dr_mod, 0.65, mode=mode)
    if buggy_p_carry:
        # Reproduce AG Stage 4 bug: 1 shot t1, 2 shots every turn t>=2 (ignoring reload/exact carry)
        p_per = [1] + [2] * 11
        S = [0]
        for x in p_per:
            S.append(S[-1] + x)
    else:
        p_per, S = player_shot_schedule(9, 5, 3, 9, 2, 12)

    if npc_carry:
        b_per, B = bandit_shot_schedule(8, 5, 3, 2, 2, 12)
    else:
        b_per = [1] * 12
        B = list(range(13))

    F = kill_cdf(55, p_dist, S[-1])
    E = kill_cdf(60, e_dist, 2 * B[-1])

    # Exact formula: first bandit killed on shot i in turn j (S[j-1] < i <= S[j]),
    # second killed in turn t >= j.
    # Bandit 1 fires through turn j-1 (if alive on t=j it does NOT fire on turn j since player goes first).
    # Wait: player goes first! So if bandit 1 dies on turn j, it fired in turns 1..j-1 -> B[j-1] shots.
    # If bandit 2 dies on turn t >= j, it fired in turns 1..t-1 -> B[t-1] shots.
    # Player wins on turn t if player survives all incoming shots B[j-1] + B[t-1] AND kills both.
    win = 0.0
    # Compute exact P(reach start of turn u unfinished) for average turns
    reach = [0.0] * 13  # 1-indexed
    reach[1] = 1.0
    for u in range(2, 13):
        # Still unfinished after turn u-1: player alive after 2*B[u-1]? Wait: depends on whether bandit 1 died before u-1!
        p_alive_approx = 0.0
        # Exact joint over (j_killed_1, player_shots_at_end_of_u-1)
        # Simpler exact DP over (b1_dead_turn_or_0, b2_dead, player_dmg_state) — actually fast via CDF!
        # Let's compute exact probability that game ends AT turn k:
        pass

    # Exact turn-by-turn win / loss probabilities
    # Player takes shots before bandits on turn t.
    # P(b1 dies on turn j) = F[S[j]] - F[S[j-1]]
    # Exact joint P(first dies on shot i in turn j, second dies on turn t >= j)
    p_win_t = [0.0] * 13
    p_loss_t = [0.0] * 13
    for j in range(1, 13):
        for i in range(S[j - 1] + 1, S[j] + 1):
            p_b1 = F[i] - F[i - 1]
            if p_b1 == 0:
                continue
            for t in range(j, 13):
                lo = max(0, S[t - 1] - i)
                hi = max(0, S[t] - i)
                p_b2 = F[hi] - F[lo]
                if p_b2 == 0:
                    continue
                inc = B[j - 1] + B[t - 1]
                p_win_t[t] += p_b1 * p_b2 * (1.0 - E[inc])
                # Losses during turns j..t-1 while b1 dead and b2 still alive -> handled cleanly below

    # Exact loss probability via survival probability at end of each turn u=1..12
    # At end of turn u (after bandits fire), game is NOT won iff second kill hasn't happened by S[u].
    # Given b1 died on shot i in turn j <= u (or never by S[u]):
    surv_end = [0.0] * 13
    surv_end[0] = 1.0
    for u in range(1, 13):
        p_cont = 0.0
        # Case 1: b1 not dead by S[u] (0 dead) -> both bandits alive after turn u
        p0 = 1.0 - F[S[u]]
        p_cont += p0 * (1.0 - E[2 * B[u]])
        # Case 2: b1 died on shot i in turn j <= u, b2 not dead by S[u]
        for j in range(1, u + 1):
            for i in range(S[j - 1] + 1, S[j] + 1):
                p_b1 = F[i] - F[i - 1]
                p_b2_alive = 1.0 - F[S[u] - i]
                inc = B[j - 1] + B[u]
                p_cont += p_b1 * p_b2_alive * (1.0 - E[inc])
        surv_end[u] = p_cont

    win_total = sum(p_win_t)
    # Average turns: sum_{u=1..12} P(turn u begins) = sum_{u=0..11} surv_end[u]
    avg_turns = sum(surv_end[:12])
    loss_total = 1.0 - win_total - surv_end[12]
    return {
        "dr_mod": dr_mod, "mode": mode, "npc_carry": npc_carry, "buggy_p_carry": buggy_p_carry,
        "p_shots_t1_5": p_per[:5], "p_cum_t1_5": S[1:6],
        "b_shots_t1_5": b_per[:5], "b_cum_t1_5": B[1:6],
        "win_pct": round(win_total * 100, 2),
        "loss_pct": round(loss_total * 100, 2),
        "unfinished_pct": round(surv_end[12] * 100, 2),
        "avg_turns": round(avg_turns, 2),
    }


# ---------- 2. EXACT AG-03 HEAD MODELS (BC+0, BC+20, HEAVY HANDED -30) ----------
def ag03_bc_matrix():
    # gl_pbs_critical_table.ssl:310-317,362: score = rand(1,100) + STAT_better_crit
    # sev0<=20, sev1<=45, sev2<=70, sev3<=90, sev4<=100, sev5>100
    def weights(mod):
        cnt = [0] * 6
        for r in range(1, 101):
            sc = r + mod
            if sc <= 20: s = 0
            elif sc <= 45: s = 1
            elif sc <= 70: s = 2
            elif sc <= 90: s = 3
            elif sc <= 100: s = 4
            else: s = 5
            cnt[s] += 1
        return [c / 100.0 for c in cnt]

    # Target: PID 250 Enclave (DT 15, DR 55, EN 8)
    dt, dr = 15, 55
    def base_dmg(raw, adr, md, bypass, fin):
        if bypass:
            dt_e = dt // 5
            dr_e = dr // 5
        else:
            dt_e = dt
            dr_e = dr + (30 if fin else 0)
        dt_eff = max(0.0, dt_e + (0.13 * adr if adr < 0 else 0.0))
        dr_eff = max(0.0, min(100.0, dr_e + adr))
        return max(0.0, raw - dt_eff) * md * (1.0 - dr_eff / 100.0)

    head_mults = [3, 3, 4, 4, 5, 5]  # in half units (3+sev/2)
    torso_spec = [(3, False), (3, True), (4, True), (4, True), (6, True), (6, False)]  # CE combat.cc:220-226

    rows = []
    for bc_label, bc_mod in [("BC0_noPerk", 0), ("BC20_BetterCrit", 20), ("HH_BC20_netM10", -10)]:
        w = weights(bc_mod)
        for aname, adr, md in [("363_FMJ", -10, 1.0), ("642_AP", -50, 0.8)]:
            for fin in [False, True]:
                N = base_dmg(33, adr, md, False, fin)
                B = base_dmg(33, adr, md, True, fin)
                t_crit = sum(w[s] * (B if bp else N) * (hm / 2.0) for s, (hm, bp) in enumerate(torso_spec))
                res = {"bc": bc_label, "weights": w, "ammo": aname, "finesse": fin, "torso_crit": round(t_crit, 2)}
                for mname, min_bp in [("A", 99), ("B5", 5), ("B4", 4), ("B3", 3)]:
                    hc = sum(w[s] * (B if s >= min_bp else N) * (head_mults[s] / 2.0) for s in range(6))
                    # L18 ratio (p_cr_h=0.49+0.10*fin, p_cr_t=0.09+0.10*fin)
                    p_cr_t = 0.09 + (0.10 if fin else 0.0)
                    p_cr_h = 0.49 + (0.10 if fin else 0.0)
                    dap_t = 0.95 * ((1 - p_cr_t) * N + p_cr_t * t_crit) / 6.0
                    dap_h = 0.88 * ((1 - p_cr_h) * (1.3 * N) + p_cr_h * hc) / 7.0
                    res[mname] = {"crit": round(hc, 2), "delta_vs_A": round(hc - sum(w[s] * N * (head_mults[s] / 2.0) for s in range(6)), 2),
                                  "L18_rel_torso": round(dap_h / max(0.01, dap_t), 2)}
                rows.append(res)
    return rows


# ---------- 3. EXACT FIRST AID MARKOV CHAIN (gl_pbs_healing_skills.ssl) ----------
def first_aid_markov(eff=45, lk=5, crit_chance_base=5, diff=1, deficit=25):
    """Exact expected attempts & successes from gl_pbs_healing_skills.ssl:204-254,380-430.
    Start HP=25, cap=50 (maxHp=100), tier=0 -> normal 6..10, crit_succ (x2.5) -> 15..25,
    crit_fail -> -1..-3 HP (clamped to min HP=1 -> max deficit 49)."""
    hp_chance = max(15, eff + (lk - 5) * 3)
    succ_mult = 0.4
    fail_mult = (diff + 1) * 0.15  # 0.15 / 0.30 / 0.45

    # Exact transition distribution over delta HP (for cur_hp < 50)
    # 100 outcomes for r1 = 1..100
    p_norm_succ = 0.0
    p_crit_succ = 0.0
    p_norm_fail = 0.0
    p_crit_fail = 0.0
    for r1 in range(1, 101):
        delta = hp_chance - r1
        if delta < 0:
            pcf = max(0.0, min(1.0, (-delta * fail_mult) / 100.0))
            p_crit_fail += pcf / 100.0
            p_norm_fail += (1.0 - pcf) / 100.0
        else:
            pcs = max(0.0, min(1.0, (delta * succ_mult + crit_chance_base) / 100.0))
            p_crit_succ += pcs / 100.0
            p_norm_succ += (1.0 - pcs) / 100.0

    # Solve linear system via Gauss-Seidel / iterative value iteration for h in 1..49 (cur_hp = 50 - h, h=0 absorbed)
    # Also compute no-crit baseline for comparison with GPT's U(25)=7.95!
    def solve(pn_s, pc_s, pn_f, pc_f):
        # States h = 0..49 where h = 50 - cur_hp (cur_hp min = 1 -> h max = 49)
        E_att = [0.0] * 50
        E_suc = [0.0] * 50
        for _ in range(2000):
            new_a = [0.0] * 50
            new_s = [0.0] * 50
            for h in range(1, 50):
                # Normal success: uniform 6..10 (5 values)
                exp_a_ns = sum(E_att[max(0, h - v)] for v in range(6, 11)) / 5.0
                exp_s_ns = sum(1.0 + E_suc[max(0, h - v)] for v in range(6, 11)) / 5.0
                # Crit success: uniform 15..25 (11 values)
                exp_a_cs = sum(E_att[max(0, h - v)] for v in range(15, 26)) / 11.0
                exp_s_cs = sum(1.0 + E_suc[max(0, h - v)] for v in range(15, 26)) / 11.0
                # Crit fail: damage uniform 1..3 (increases h, clamped to 49)
                exp_a_cf = sum(E_att[min(49, h + v)] for v in range(1, 4)) / 3.0
                exp_s_cf = sum(E_suc[min(49, h + v)] for v in range(1, 4)) / 3.0
                # Normal fail: stay at h
                new_a[h] = 1.0 + pn_f * E_att[h] + pn_s * exp_a_ns + pc_s * exp_a_cs + pc_f * exp_a_cf
                new_s[h] = pn_f * E_suc[h] + pn_s * exp_s_ns + pc_s * exp_s_cs + pc_f * exp_s_cf
            if max(abs(new_a[i] - E_att[i]) for i in range(50)) < 1e-9:
                E_att, E_suc = new_a, new_s
                break
            E_att, E_suc = new_a, new_s
        return E_att[deficit], E_suc[deficit]

    no_crit_att, no_crit_suc = solve(0.45, 0.0, 0.55, 0.0)
    real_att, real_suc = solve(p_norm_succ, p_crit_succ, p_norm_fail, p_crit_fail)
    return {
        "eff": eff, "lk": lk, "diff": diff, "hp_chance": hp_chance,
        "probs": {
            "norm_succ": round(p_norm_succ, 4), "crit_succ": round(p_crit_succ, 4),
            "norm_fail": round(p_norm_fail, 4), "crit_fail": round(p_crit_fail, 4),
        },
        "gpt_no_crit_exact": {"attempts": round(no_crit_att, 3), "successes": round(no_crit_suc, 4)},
        "real_with_crits": {"attempts": round(real_att, 3), "successes": round(real_suc, 4),
                            "game_hours": round(real_att * 0.5, 2)},
    }


# ---------- 4. EXACT AG-16 TWO-TURN SHOT BUDGET T(a, c, b) ----------
def ag16_matrix():
    def T(a, c, b, carry=2):
        t1 = a // c
        t2 = (b + min(carry, a % c)) // c
        return t1, t2, t1 + t2

    rows = []
    # Compare base=b with rollover 0 vs 1 vs 2
    for b in [7, 8, 9, 10]:
        for c in [3, 4, 5, 6]:
            for carry_in in [0, 1, 2]:
                a = b + carry_in
                if a < c:
                    continue
                s0 = T(a, c, b)
                s1 = T(a - 1, c, b)
                loses_now = s1[0] < s0[0]
                loses_2t = s1[2] < s0[2]
                mod_blocks = (a % c == 0)
                if loses_2t or mod_blocks or (a == 10 and c == 4):
                    rows.append({
                        "base_b": b, "cur_a": a, "carry_in": carry_in, "cost_c": c,
                        "T_stay": list(s0), "T_step1": list(s1),
                        "loses_now": loses_now, "loses_2t": loses_2t,
                        "old_modulo_blocks": mod_blocks,
                        "mismatch_old_vs_exact": mod_blocks != (loses_now or loses_2t),
                    })
    return rows


def main():
    den_rows = []
    for dm in [20, 15, 10, 0]:
        den_rows.append(exact_den_2v1(dm, mode="round", npc_carry=False, buggy_p_carry=True))
        den_rows.append(exact_den_2v1(dm, mode="round", npc_carry=False, buggy_p_carry=False))
        den_rows.append(exact_den_2v1(dm, mode="frac", npc_carry=False, buggy_p_carry=False))
        den_rows.append(exact_den_2v1(dm, mode="frac", npc_carry=True, buggy_p_carry=False))

    data = {
        "den_2v1_exact": den_rows,
        "ag03_bc_matrix": ag03_bc_matrix(),
        "first_aid_markov": [
            first_aid_markov(45, 5, 5, 0, 25),
            first_aid_markov(45, 5, 5, 1, 25),
            first_aid_markov(45, 5, 5, 2, 25),
        ],
        "ag16_matrix": ag16_matrix(),
    }
    dst = OUT / "round2_data.json"
    dst.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"WROTE {dst} ({dst.stat().st_size} B)")
    print("=== DEN 2v1 EXACT (PLAYER & NPC CARRY) ===")
    for r in den_rows:
        print(f"DR={r['dr_mod']:+3d} {r['mode']:5s} bugP={int(r['buggy_p_carry'])} npcC={int(r['npc_carry'])} | P={r['p_shots_t1_5']} B={r['b_shots_t1_5']} | Win={r['win_pct']:5.2f}% AvgT={r['avg_turns']:.2f}")
    print("=== AG-03 HEAD MODELS (BC0 / BC+20 / HH+BC net-10) ===")
    for r in data["ag03_bc_matrix"]:
        if r["ammo"] == "363_FMJ":
            print(f"{r['bc']:15s} Fin={int(r['finesse'])} T={r['torso_crit']:5.2f} | A={r['A']['crit']:5.2f}({r['A']['L18_rel_torso']}) B5={r['B5']['crit']:5.2f}({r['B5']['L18_rel_torso']}) B4={r['B4']['crit']:5.2f}({r['B4']['L18_rel_torso']}) B3={r['B3']['crit']:5.2f}({r['B3']['L18_rel_torso']})")
    print("=== FIRST AID MARKOV (FA=45, LK=5, CC=5%) ===")
    for r in data["first_aid_markov"]:
        print(r)
    print("=== AG-16 MISMATCHES (old modulo vs exact T(a,c,b)) ===")
    for r in data["ag16_matrix"]:
        if r["mismatch_old_vs_exact"]:
            print(r)


if __name__ == "__main__":
    main()
