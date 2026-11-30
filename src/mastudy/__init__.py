"""Moving average crossover study."""
from .grid import Variant, make_grid, grid_positions, evaluate_grid
from .backtest import daily_returns, strategy_returns
from .metrics import sharpe, cagr, max_drawdown, summarize

__all__ = [
    "Variant", "make_grid", "grid_positions", "evaluate_grid",
    "daily_returns", "strategy_returns", "sharpe", "cagr", "max_drawdown", "summarize",
]
