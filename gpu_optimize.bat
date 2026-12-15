@echo off
REM GPU Optimization Setup for NVIDIA RTX 2080 Ti
REM This script sets environment variables to limit GPU usage

SET CUDA_VISIBLE_DEVICES=0
SET OPENBLAS_NUM_THREADS=4
SET MKL_NUM_THREADS=4  
SET OMP_NUM_THREADS=4
SET VECLIB_MAXIMUM_THREADS=4
SET NUMEXPR_NUM_THREADS=4
SET QUANTUM_USE_OPENMP=true

echo Environment variables set for GPU optimization
pause
