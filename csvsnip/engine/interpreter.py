from ..ast.nodes import Decompose, PartitionRows, Slice

from .decomposition import execute_decompose
from .operations import execute_partition, execute_slice


class Interpreter:

    def execute(self, operation, output):
        if isinstance(operation, Slice):
            return execute_slice(operation, output)

        if isinstance(operation, PartitionRows):
            return execute_partition(operation, output)

        if isinstance(operation, Decompose):
            return execute_decompose(operation, output)

        raise TypeError(
            f"Unsupported operation: {type(operation).__name__}"
        )
