import pytest
import time
import tracemalloc
import json
from pathlib import Path


def pytest_addoption(parser):
    parser.addoption(
        "--benchmark",
        action="store_true",
        default=False,
        help="Enable performance benchmarking"
    )
    parser.addoption(
        "--benchmark-pnml",
        action="store",
        default="testcases/task1/test_6/example.pnml",
        help="Path to PNML file to use for the custom benchmark"
    )
    parser.addoption(
        "--benchmark-timeout",
        action="store",
        type=float,
        default=60.0,
        help="Per-algorithm timeout in seconds for the custom benchmark"
    )
    parser.addoption(
        "--benchmark-algs",
        action="store",
        default="BFS,DFS,BDD",
        help="Comma-separated list of algorithms to run: BFS,DFS,BDD"
    )
    parser.addoption(
        "--benchmark-latex",
        action="store_true",
        default=False,
        help="Output an additional LaTeX formatted table of results"
    )


def _benchmark_worker(alg, pn_tuple, out_q):
    """Module-level worker for running an algorithm in a separate process.
    This avoids nested function pickling issues with multiprocessing.
    """
    try:
        import tracemalloc
        import time as _time
        import numpy as _np
        from src.task1 import PetriNet as _PetriNet
        from src.task2 import BFS as _BFS, DFS as _DFS
        from src.task3 import BDD as _BDD
        from dd.autoref import BDD as _BDDManager

        place_ids_, trans_ids_, place_names_, trans_names_, I_, O_, M0_ = pn_tuple
        pn_obj = _PetriNet(place_ids_, trans_ids_, place_names_, trans_names_, _np.array(I_), _np.array(O_), _np.array(M0_))

        tracemalloc.start()
        start = _time.perf_counter()

        if alg == 'BFS':
            out = _BFS(pn_obj).compute_reachable()
            num_states = len(out)
            elapsed = _time.perf_counter() - start
        elif alg == 'DFS':
            out = _DFS(pn_obj).compute_reachable()
            num_states = len(out)
            elapsed = _time.perf_counter() - start
        elif alg == 'BDD':
            manager_ = _BDDManager()
            for pid in place_ids_:
                try:
                    manager_.declare(pid)
                except Exception:
                    pass
                try:
                    manager_.declare(f"{pid}_prime")
                except Exception:
                    pass
            _, count, elapsed = _BDD(pn_obj, manager_).compute_reachable(report_time=True)
            num_states = int(count)
        else:
            raise ValueError(f"Unknown algorithm: {alg}")

        current_, peak_ = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        out_q.put({
            'ok': True,
            'time_s': elapsed,
            'memory_mb': peak_ / (1024 * 1024),
            'states': num_states
        })
    except Exception as e:
        out_q.put({'ok': False, 'error': str(e)})


def pytest_terminal_summary(terminalreporter, exitstatus, config):
    # Always run custom benchmark if requested
    if config.getoption("--benchmark"):
        run_custom_benchmark(terminalreporter, config)


def run_custom_benchmark(terminalreporter, config):
    import tracemalloc
    import time
    import numpy as np
    from pathlib import Path
    from src.task1 import PetriNet
    from src.task2 import BFS, DFS
    from src.task3 import BDD as BDD_Symbolic
    from dd.autoref import BDD as BDDManager

    pnml_path = config.getoption("--benchmark-pnml")
    thresholds = [15]
    algorithms = ["BFS", "DFS", "BDD"]

    try:
        base_pn = PetriNet.from_pnml(pnml_path)
    except Exception as e:
        terminalreporter.write_line(f"Failed to parse PNML file '{pnml_path}': {e}")
        return

    # Ensure thresholds do not exceed the available number of places
    max_places = len(base_pn.place_ids)
    thresholds = [t for t in thresholds if t <= max_places]
    if not thresholds:
        terminalreporter.write_line(
            f"No thresholds to benchmark: PNML has {max_places} places, but thresholds were {thresholds}"
        )
        return

    results = {t: {alg: {} for alg in algorithms} for t in thresholds}

    # parse algorithms from CLI option
    algs_option = config.getoption("--benchmark-algs") or "BFS,DFS,BDD"
    algorithms = [x.strip().upper() for x in algs_option.split(',') if x.strip()]
    timeout_sec = float(config.getoption("--benchmark-timeout") or 60.0)

    for t in thresholds:
        # Create sub-PetriNet with first t places
        sub_place_ids = base_pn.place_ids[:t]
        sub_place_names = base_pn.place_names[:t]
        sub_I = base_pn.I[:, :t]
        sub_O = base_pn.O[:, :t]
        sub_M0 = base_pn.M0[:t]

        pn_sub = PetriNet(sub_place_ids, base_pn.trans_ids, sub_place_names, base_pn.trans_names, sub_I, sub_O, sub_M0)

        import multiprocessing

        pn_tuple = (pn_sub.place_ids, pn_sub.trans_ids, pn_sub.place_names, pn_sub.trans_names, pn_sub.I.tolist(), pn_sub.O.tolist(), pn_sub.M0.tolist())

        for alg in algorithms:
            # run each algorithm with a timeout
            q = multiprocessing.Queue()
            p = multiprocessing.Process(target=_benchmark_worker, args=(alg, pn_tuple, q))
            p.start()
            p.join(timeout_sec)
            if p.is_alive():
                p.terminate()
                p.join()
                results[t][alg] = {'time_s': None, 'memory_mb': None, 'states': None, 'timeout': True}
            else:
                if not q.empty():
                    res = q.get()
                    if res.get('ok'):
                        results[t][alg] = {'time_s': res['time_s'], 'memory_mb': res['memory_mb'], 'states': res['states'], 'timeout': False}
                    else:
                        results[t][alg] = {'time_s': None, 'memory_mb': None, 'states': None, 'error': res.get('error'), 'timeout': False}
                else:
                    results[t][alg] = {'time_s': None, 'memory_mb': None, 'states': None, 'error': 'No response from worker', 'timeout': False}

    # Print nicely
    terminalreporter.write_line("")
    terminalreporter.write_line("=" * 80)
    terminalreporter.write_line("CUSTOM BENCHMARK: BFS vs DFS vs BDD for single PNML")
    terminalreporter.write_line("PNML: " + str(pnml_path))
    terminalreporter.write_line("Thresholds (first N places): " + ", ".join(map(str, thresholds)))
    terminalreporter.write_line("=" * 80)
    terminalreporter.write_line("")

    terminalreporter.write_line(f"{'Places':<10} {'Algo':<6} {'Time (s)':<12} {'Memory (MB)':<15} {'States':<8}")
    terminalreporter.write_line('-' * 80)
    for t in thresholds:
        for alg in algorithms:
            data = results[t].get(alg, {})
            time_val = data.get('time_s')
            mem_val = data.get('memory_mb')
            states_val = data.get('states')
            time_str = f"{time_val:<12.6f}" if time_val is not None else f"{'TIMEOUT':<12}"
            mem_str = f"{mem_val:<15.4f}" if mem_val is not None else f"{'N/A':<15}"
            states_str = f"{states_val:<8}" if states_val is not None else f"{'N/A':<8}"
            terminalreporter.write_line(f"{t:<10} {alg:<6} {time_str} {mem_str} {states_str}")
        # comparisons
        bfs = results[t].get('BFS')
        dfs = results[t].get('DFS')
        bdd = results[t].get('BDD')
        # avoid division by zero
        def safe_ratio(a, b):
            try:
                return a / b
            except Exception:
                return float('inf')

        terminalreporter.write_line("\n  Comparisons:")
        if bfs and dfs and bfs.get('time_s') and dfs.get('time_s'):
            terminalreporter.write_line(f"    Time: DFS/BFS = {safe_ratio(dfs['time_s'], bfs['time_s']):.2f}x")
        else:
            terminalreporter.write_line(f"    Time: DFS/BFS = N/A")
        if bfs and bdd and bfs.get('time_s') and bdd.get('time_s'):
            terminalreporter.write_line(f"    Time: BDD/BFS = {safe_ratio(bdd['time_s'], bfs['time_s']):.2f}x")
        else:
            terminalreporter.write_line(f"    Time: BDD/BFS = N/A")
        if bfs and dfs and bfs.get('memory_mb') and dfs.get('memory_mb'):
            terminalreporter.write_line(f"    Memory: DFS/BFS = {safe_ratio(dfs['memory_mb'], bfs['memory_mb']):.2f}x")
        else:
            terminalreporter.write_line(f"    Memory: DFS/BFS = N/A")
        if bfs and bdd and bfs.get('memory_mb') and bdd.get('memory_mb'):
            terminalreporter.write_line(f"    Memory: BDD/BFS = {safe_ratio(bdd['memory_mb'], bfs['memory_mb']):.2f}x")
        else:
            terminalreporter.write_line(f"    Memory: BDD/BFS = N/A")
        terminalreporter.write_line("")

    # Save custom benchmark results
    output_file_custom = Path('evaluation/benchmark_results_custom.json')
    output_file_custom.parent.mkdir(exist_ok=True)
    # Averages across thresholds
    avg_summary = {}
    for alg in algorithms:
        times = [results[t][alg]['time_s'] for t in thresholds if results[t][alg].get('time_s') is not None]
        mems = [results[t][alg]['memory_mb'] for t in thresholds if results[t][alg].get('memory_mb') is not None]
        avg_summary[alg] = {
            'avg_time_s': (sum(times) / len(times)) if times else None,
            'avg_memory_mb': (sum(mems) / len(mems)) if mems else None
        }

    with open(output_file_custom, 'w') as f:
        json.dump({"pnml": pnml_path, "thresholds": thresholds, "results": results, "averages": avg_summary}, f, indent=2)
    terminalreporter.write_line(f"Custom benchmark results saved to: {output_file_custom}")
    terminalreporter.write_line("")

    terminalreporter.write_line("Overall Averages across thresholds:")
    terminalreporter.write_line(f"{'Algorithm':<8} {'Avg Time (s)':<15} {'Avg Memory (MB)':<15}")
    for alg in algorithms:
        a_time = avg_summary[alg]['avg_time_s']
        a_mem = avg_summary[alg]['avg_memory_mb']
        time_str = f"{a_time:<15.6f}" if a_time is not None else f"{'N/A':<15}"
        mem_str = f"{a_mem:<15.4f}" if a_mem is not None else f"{'N/A':<15}"
        terminalreporter.write_line(f"{alg:<8} {time_str} {mem_str}")
    terminalreporter.write_line("")