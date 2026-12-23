"""Write an ONNX model with one fixed box, to test the deployment without a trained model.

Not for demonstrations: it "finds" the same box on every photo.
"""
import sys

import numpy as np
import onnx
from onnx import TensorProto, helper

output = np.array([[[320], [320], [100], [50], [0.9]]], np.float32)
graph = helper.make_graph(
    [helper.make_node("Constant", [], ["output0"], value=onnx.numpy_helper.from_array(output))],
    "stub", [helper.make_tensor_value_info("images", TensorProto.FLOAT, [1, 3, 640, 640])],
    [helper.make_tensor_value_info("output0", TensorProto.FLOAT, output.shape)])
model = helper.make_model(graph, opset_imports=[helper.make_opsetid("", 17)])
model.ir_version = 9
onnx.save(model, sys.argv[1])
