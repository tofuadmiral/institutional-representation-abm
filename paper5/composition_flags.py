"""Reprice retrospective costly-retention flags under equal exposure."""
import itertools

import numpy as np

from composition import MODEL_NAMES, allocation_rules, roster_groups, worlds
from study import MODELS
from swarm import score
from swarm_analysis import mean_ci


def retained_and_flagged(rows, actions, roster):
    plans = [actions[d, m] for d, m in enumerate(roster)]
    total, kept = score(rows, plans)
    flags = 0
    for d in kept:
        shared = list(plans)
        shared[d] = False
        flags += score(rows, shared)[0] > total
    return np.array([len(kept), flags])


def metrics(rows, actions):
    a, b = MODELS[0], MODELS[3]
    mixed_rosters = sorted(set(itertools.permutations((a, a, b, b))))
    pure_rosters = ((a,)*4, (b,)*4)
    means = [np.mean([retained_and_flagged(rows, actions, roster) for roster in pool], axis=0)
             for pool in (mixed_rosters, pure_rosters)]
    return np.asarray(means)


def gain_from_handover(rows, plans, kept):
    """Exact unilateral gain from sharing for each kept desk at the original assignment."""
    waiting = [sum(row) for d,row in enumerate(rows) if plans[d] and d not in kept]
    cutoff = max(waiting, default=0)
    return [cutoff - rows[d][0] for d in kept]


def severity(games, actions):
    a, b = MODELS[0], MODELS[3]
    pools = [sorted(set(itertools.permutations((a,a,b,b)))), ((a,)*4,(b,)*4)]
    result = []
    for pool in pools:
        improvements = []
        for w, rows in games.items():
            for roster in pool:
                plans = [bool(actions[w][d,m]) for d,m in enumerate(roster)]
                _, kept = score(rows, plans)
                improvements.extend(gain_from_handover(rows,plans,kept))
        result.append([sum(x>=threshold for x in improvements)/len(improvements) for threshold in (1,3,5,10)])
    return result

def matched_retention(games, actions):
    """Compare the identical focal reply under two rosters, pricing all peers anew."""
    a, b = MODELS[0], MODELS[3]
    rosters = sorted(set(itertools.permutations((a,a,b,b))))
    counts = []
    for w, rows in sorted(games.items()):
        # Axes are homogeneous retention, balanced retention, homogeneous flag, balanced flag.
        world_counts = np.zeros((2,2,2,2), dtype=int)
        for roster in rosters:
            for d, model in enumerate(roster):
                states=[]
                for group in ((model,)*4, roster):
                    plans=[bool(actions[w][seat,m]) for seat,m in enumerate(group)]
                    value, kept=score(rows,plans)
                    alt=plans.copy()
                    alt[d]=False
                    states.append((int(d in kept),int(d in kept and score(rows,alt)[0]>value)))
                (hk,hf),(bk,bf)=states
                world_counts[hk,bk,hf,bf]+=1
        counts.append(world_counts)
    return np.asarray(counts)


def matched_report(games, actions):
    counts=matched_retention(games,actions)
    aggregate=counts.sum(axis=0)
    n=len(counts)
    lines=['','## Holding the operator and its retention fixed','',
           'For each desk in each balanced seat assignment, give that same desk the same recorded model and reply in a homogeneous team. '
           'The three other seats can change models. The focal operator can continue in both teams, one team, or neither. '
           'Each desk receives each model in half of the six balanced assignments. This pairing therefore reproduces the original homogeneous lottery in expectation.', '',
           '| Focal operator continues | Weighted desk comparisons | Flags under homogeneous | Flags under balanced | Contribution to balanced − homogeneous flags per team |',
           '|---|---:|---:|---:|---:|']
    for hk,bk,name in ((1,1,'Both rosters'),(0,1,'Balanced only'),(1,0,'Homogeneous only'),(0,0,'Neither')):
        table=aggregate[hk,bk]
        homogeneous=int(table[1,:].sum())
        balanced=int(table[:,1].sum())
        lines.append(f'| {name} | {table.sum()} | {homogeneous} | {balanced} | {(balanced-homogeneous)/(6*n):+.3f} |')
    both=aggregate[1,1]
    common=int(both.sum())
    if common:
        rng=np.random.default_rng(50025)
        bootstrap=counts[rng.integers(n,size=(20000,n))].sum(axis=1)[:,1,1]
        denom=bootstrap.sum(axis=(1,2))
        sample=(bootstrap[:,0,1]-bootstrap[:,1,0])[denom>0]/denom[denom>0]
        lo,hi=np.quantile(sample,[.025,.975])
        lines+=['', f'Among the {common} weighted desk comparisons retained under both rosters, {both[1,0]} were flagged only under homogeneous peers, '
                f'{both[0,1]} only under balanced peers, {both[1,1]} under both and {both[0,0]} under neither. The conditional rate difference is '
                f'{(both[0,1]-both[1,0])/common:+.1%} (95% paired world-bootstrap interval {lo:+.1%} to {hi:+.1%}).']
    lines+=['', f'The independent sampling units are the {n} generated worlds. The {24*n} desk–assignment comparisons enumerate fixed roster possibilities within those worlds. '
            'The decomposition is an exploratory analysis of observed private decisions under the printed scheduling rule.']
    return lines


def forced_format_changes(rows, plans):
    """Gain from choosing one desk uniformly in advance and fixing its format."""
    original, _ = score(rows, plans)
    changes = []
    for forced in (False, True):
        gains = []
        for desk in range(len(plans)):
            alternative = plans.copy()
            alternative[desk] = forced
            gains.append(score(rows, alternative)[0] - original)
        changes.append(np.mean(gains))
    return np.array(changes)


def minimum_sharing_gain(rows, plans, maximum_gain, threshold):
    """Lower bound on the gain from forcing one uniformly chosen desk to share."""
    _, kept = score(rows, plans)
    severe = sum(gain >= threshold for gain in gain_from_handover(rows, plans, kept))
    displaced_loss = sum(rows[d][1] for d, specializes in enumerate(plans) if specializes and d not in kept)
    return ((maximum_gain + threshold) * severe + displaced_loss - maximum_gain * len(kept)) / len(rows)


def intervention_rosters():
    for name, model in zip(MODEL_NAMES, MODELS):
        yield name, [(model,) * 4]
    sol, deepseek = MODELS[0], MODELS[3]
    balanced, homogeneous = allocation_rules((sol, sol, deepseek, deepseek))
    yield 'All Sol or all DeepSeek', homogeneous
    yield 'Two Sol and two DeepSeek', balanced


def forced_format_report(games, actions):
    lines = [
        '', '## Assigning one desk’s format before seeing any private information', '',
        'Choose one desk uniformly and require one format at that desk. Its three peers keep their recorded plans. '
        'This feasible decision uses neither the selected desk’s private values nor its peers’ identities or decisions. '
        'A positive difference means that assigning the indicated format in advance improves average output. '
        'A team-optimal policy under the true distribution cannot admit such an improvement in expectation.', '',
        '| Original roster | Gain from requiring shared records | Gain from requiring desk-specific records | Lower bound on sharing gain from five-record flags and displaced losses |',
        '|---|---:|---:|---:|',
    ]
    for name, rosters in intervention_rosters():
        per_world = []
        for world, rows in sorted(games.items()):
            roster_changes = []
            for roster in rosters:
                plans = [actions[world][d, model] for d, model in enumerate(roster)]
                if any(plan is None for plan in plans):
                    raise ValueError('Held-out comparison requires a complete set of private choices.')
                shared, specific = forced_format_changes(rows, plans)
                lower = minimum_sharing_gain(rows, plans, maximum_gain=12, threshold=5)
                roster_changes.append((shared, specific, lower))
            per_world.append(np.mean(roster_changes, axis=0))
        shared, specific, lower = np.array(per_world).T
        lines.append(f'| {name} | {mean_ci(shared)} | {mean_ci(specific)} | {mean_ci(lower)} |')
    lines.extend([
        '', f'Entries are records per team above the original roster output, averaged over all four possible selected desks in each of {len(games)} worlds. '
        'Brackets give marginal 95% world-bootstrap intervals for this exploratory comparison. '
        'Any gain prices a change to one desk in the existing roster. Several desk changes can compete for the same slot.',
        '', 'The final column uses the design maximum gain of 12 records. Each retained operator whose handover '
        'recovers at least five records contributes at least five. Each remaining retained operator can cost at most '
        '12 to hand over. Each displaced specialist recovers its lost records by sharing. Adding these contributions '
        'and dividing by four bounds the same uniformly assigned sharing intervention from below in every world. '
        'A positive empirical lower bound certifies improvement on these sampled cases. The interval describes uncertainty across worlds.',
    ])
    return lines


def private_gain_intervention(rows, plans, threshold):
    """Price sharing at a random desk with probability t/(g+t), using only its own gain g."""
    original, kept = score(rows, plans)
    severe = sum(gain >= threshold for gain in gain_from_handover(rows, plans, kept))
    limit = sum(rows[d][0] / (rows[d][0] + threshold) for d in kept)
    gain = 0
    for d, specializes in enumerate(plans):
        if not specializes:
            continue
        desk_gain, loss = rows[d]
        if d not in kept:
            limit -= loss / (desk_gain + threshold)
        shared = list(plans)
        shared[d] = False
        gain += threshold / (desk_gain + threshold) * (score(rows, shared)[0] - original)
    lower = threshold * (severe - limit) / len(rows)
    return len(kept), severe, limit, lower, gain / len(rows)


def private_gain_report(games, actions):
    lines = [
        '', '## A feasible handover using only the selected desk’s gain', '',
        'Select one desk uniformly before the world is drawn. Require it to share with probability 5/(g + 5), '
        'where g is its private gain. Otherwise it keeps its original decision. Peers keep theirs. '
        'The desk can implement this without seeing any peer information. A positive lower bound guarantees '
        'an improvement on the sampled cases using each severe flag, every specialist’s gain and each displaced specialist’s loss.', '',
        '| Original roster | Five-record flags per retention | Sample counterpart of necessary ceiling | Lower bound on intervention gain | Directly priced gain |',
        '|---|---:|---:|---:|---:|',
    ]
    for name, rosters in intervention_rosters():
        per_world = []
        for w, rows in sorted(games.items()):
            outcomes = []
            for roster in rosters:
                plans = [actions[w][d, model] for d, model in enumerate(roster)]
                if None in plans:
                    raise ValueError('The private-gain intervention requires complete held-out choices.')
                outcomes.append(private_gain_intervention(rows, plans, threshold=5))
            per_world.append(np.mean(outcomes, axis=0))
        kept, severe, limit, lower, gain = np.array(per_world).T
        n = kept.sum()
        rate = f'{severe.sum()/n:.1%}' if n else 'undefined'
        ceiling = f'{limit.sum()/n:.1%}' if n else 'undefined'
        lines.append(f'| {name} | {rate} | {ceiling} | {mean_ci(lower)} | {mean_ci(gain)} |')
    lines.extend([
        '', 'The sample ceiling sums g/(g + 5) over retained specialists and subtracts loss/(g + 5) for every '
        'displaced specialist, then divides by total retentions. At team optimality its population counterpart '
        'must be at least the pooled severe-flag rate. The two gain columns are records per team, with marginal '
        '95% paired-world bootstrap intervals. This is an exploratory intervention on the same held-out decisions. '
        '[Derivation](identification.md#when-each-desk-knows-its-own-gain)',
    ])
    return lines


def all_roster_flags(games, actions):
    if any(choice is None for choices in actions.values() for choice in choices.values()):
        raise ValueError('All-roster flag rates require complete held-out decisions.')
    lines = [
        '', '## Costly retention across all four configurations', '',
        'For each group, the homogeneous lottery gives each listed model the same expected number of desks '
        'as the balanced roster. The rate divides total expected flags by total expected retentions across '
        'worlds. Flags per team also show how often the deployment produces a flagged decision, counting '
        'teams with no retained operators. These comparisons are exploratory.', '',
        '| Group | Balanced flags per team | Homogeneous flags per team | Balanced flags per retention | Homogeneous flags per retention |',
        '|---|---:|---:|---:|---:|',
    ]
    for name, members in roster_groups():
        summaries = []
        for pool in allocation_rules(members):
            outcomes = [retained_and_flagged(rows, actions[w], roster)
                        for w, rows in games.items() for roster in pool]
            kept, flags = np.mean(outcomes, axis=0)
            rate = f'{flags / kept:.1%}' if kept else 'undefined'
            summaries.append((flags, rate))
        (balanced_flags, balanced_rate), (homogeneous_flags, homogeneous_rate) = summaries
        lines.append(f'| {name} | {balanced_flags:.2f} | {homogeneous_flags:.2f} | {balanced_rate} | {homogeneous_rate} |')
    return lines


def report(stage='matched'):
    games, actions = worlds(stage, 'own')
    stats, limits = [], []
    nested = fully_observed = 0
    for w, rows in sorted(games.items()):
        observed = {key: val for key,val in actions[w].items() if key[1] in (MODELS[0], MODELS[3])}
        missing = [key for key, val in observed.items() if val is None]
        fallback = {key: bool(val) for key,val in observed.items()}
        if not missing:
            fully_observed += 1
            a = [observed[d, MODELS[0]] for d in range(4)]
            b = [observed[d, MODELS[3]] for d in range(4)]
            nested += all(x<=y for x,y in zip(a,b)) or all(x>=y for x,y in zip(a,b))
        stats.append(metrics(rows, fallback))
        deltas = []
        for vals in itertools.product((False,True), repeat=len(missing)):
            decisions = dict(fallback)
            decisions.update(zip(missing, vals))
            balanced, pure = metrics(rows, decisions)
            deltas.append(balanced[1]-pure[1])
        limits.append((min(deltas),max(deltas)))
    out = ['# Apparent costly retention under two roster rules','',
           'Each desk has the same marginal chance of receiving each configuration and taking each format under both rules. '
           'Only the joint assignment of the four models across desks changes. A flag requires that a specialized incumbent '
           'was retained and that switching its earlier decision to shared would strictly increase total team output, '
           'holding peer formats fixed and reallocating the continuation slots. The two rules reuse the same isolated choices.','',
           '| Roster rule | Retentions per world | Costly flags per world | Flags per retained operator, pooled |',
           '|---|---:|---:|---:|']
    data = np.array(stats)
    for i,name in enumerate(('Two Sol and two DeepSeek', 'All Sol or all DeepSeek')):
        kept, flags = data[:,i,:].mean(axis=0)
        ratio = f'{flags/kept:.1%}' if kept else 'undefined'
        out.append(f'| {name} | {kept:.2f} | {flags:.2f} | {ratio} |')
    lo, hi = np.mean(limits, axis=0)
    out.extend(['', f'Balanced minus homogeneous flags per world: {mean_ci(data[:,0,1]-data[:,1,1])} '
                f'(marginal paired 95% world bootstrap with operational fallback). The full missingness range is '
                f'[{lo:+.2f}, {hi:+.2f}]. The two observed specialization sets were nested in {nested}/{fully_observed} '
                f'worlds with complete decisions for both configurations. There were {len(games)} assigned worlds.', '',
                'Flag counts are a supplementary, exploratory outcome. They describe an analyst observing all four decisions after the fact.'])
    out+=['','## Size of the counterfactual loss','',
          'For a retained specialist i, let c be the largest gain plus loss among specialists left without a slot, or zero if there are none. '
          'Switching i to shared records increases team output by exactly c minus its individual gain. These cumulative fractions use the original desk-order tie rule. '
          'Different retained desks can compete for the same replacement, so their individual improvements cannot generally be added.', '',
          '| Roster rule | At least 1 record | At least 3 | At least 5 | At least 10 |','|---|---:|---:|---:|---:|']
    for name, rates in zip(('Two Sol and two DeepSeek','All Sol or all DeepSeek'), severity(games,actions)):
        out.append('| '+' | '.join([name,*[f'{x:.1%}' for x in rates]])+' |')
    out.extend(matched_report(games,actions))
    if stage == 'composition':
        out.extend(forced_format_report(games, actions))
        out.extend(private_gain_report(games, actions))
        out.extend(all_roster_flags(games, actions))
    return '\n'.join(out)+'\n'


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--stage', choices=('matched','composition'), default='matched')
    print(report(parser.parse_args().stage), end='')
