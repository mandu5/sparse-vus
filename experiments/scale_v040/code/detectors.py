"""Detector configurations. Every score comes from the unmodified TSB-AD wrapper
(TheDatumOrg/TSB-AD 2d7471e). A name maps to (wrapper, kwargs, needs_train)."""
C = {
 # point-wise and windowed detectors at the TSB-AD "optimal" univariate settings
 'IForest': ('IForest', dict(slidingWindow=1, n_estimators=200), 0),
 'Sub_IForest': ('Sub_IForest', dict(periodicity=1, n_estimators=150), 0),
 'LOF': ('LOF', dict(n_neighbors=50), 0),
 'Sub_LOF': ('Sub_LOF', dict(periodicity=2, n_neighbors=30), 0),
 'POLY': ('POLY', dict(periodicity=1, power=4), 0),
 'MatrixProfile': ('MatrixProfile', dict(periodicity=1), 0),
 'SR': ('SR', dict(periodicity=1), 0),
 'FFT': ('FFT', dict(), 0),
 'Sub_PCA': ('Sub_PCA', dict(periodicity=1, n_components=None), 0),
 'PCA': ('PCA', dict(slidingWindow=100), 0),
 'HBOS': ('HBOS', dict(), 0),
 'Sub_HBOS': ('Sub_HBOS', dict(periodicity=1, n_bins=10), 0),
 'KNN': ('KNN', dict(), 0),
 'Sub_KNN': ('Sub_KNN', dict(periodicity=2, n_neighbors=50), 0),
 'KMeansAD_U': ('KMeansAD_U', dict(periodicity=2, n_clusters=10), 0),
 'COPOD': ('COPOD', dict(), 0),
 'CBLOF': ('CBLOF', dict(), 0),
 'EIF': ('EIF', dict(), 0),
 'RobustPCA': ('RobustPCA', dict(), 0),
 'HSF_U': ('HSF_U', dict(), 0),
 'HSF_Causal': ('HSF_Causal', dict(), 0),
 'OCSVM': ('OCSVM', dict(), 1),
 'Sub_OCSVM': ('Sub_OCSVM', dict(periodicity=2, kernel='rbf'), 1),
 'MCD': ('MCD', dict(), 1),
 'Sub_MCD': ('Sub_MCD', dict(periodicity=1, support_fraction=None), 1),
 'MSGeomAD': ('MSGeomAD', dict(weights=(2.0,1.4,0.6,1.0,0.5), clip_bounds=(-5.0,20.0), top2_mix=0.25), 1),
 'Left_STAMPi': ('Left_STAMPi', dict(), 1),
 'KNN_MeanRef': ('KNN_MeanRef', dict(k_dist=5, k_ref=10, periodicity=1, min_window=8, max_windows=20000), 0),
 'MMPAD': ('MMPAD', dict(n_neighbor=5), 0),
 'GravBits': ('GravBits', dict(), 1),
 'AutoEncoder': ('AutoEncoder', dict(window_size=100, hidden_neurons=[128, 64]), 1),
 'CNN': ('CNN', dict(window_size=50, num_channel=[32, 32, 40]), 1),
 'LSTMAD': ('LSTMAD', None, 1),
 'FITS': ('FITS', None, 1),
 'USAD': ('USAD', None, 1),
 'Donut': ('Donut', None, 1),
 'OmniAnomaly': ('OmniAnomaly', None, 1),
 'TranAD': ('TranAD', None, 1),
 'TimesNet': ('TimesNet', None, 1),
 'AnomalyTransformer': ('AnomalyTransformer', None, 1),
 'KMeansAD': ('KMeansAD', dict(n_clusters=20, window_size=20), 0),
 'DRkNN': ('DRkNN', dict(), 1),
 'DualRefKNN': ('DualRefKNN', dict(k=3, max_ref=10000, shape_len=32, device='cpu'), 1),
 'PrismAD': ('PrismAD', dict(), 1),
 'NeuroPrism': ('NeuroPrism', dict(seed=2024), 1),
}

# 32 distinct TSB-AD wrappers, frozen before any metric was computed. Left out for
# cost or memory only: Left_STAMPi, RobustPCA (constant on one channel), MMPAD, CNN,
# LSTMAD, FITS, Donut, OmniAnomaly, TimesNet, AnomalyTransformer, DRkNN, DualRefKNN, NeuroPrism.
MAIN=('IForest Sub_IForest LOF Sub_LOF POLY MatrixProfile SR FFT Sub_PCA PCA HBOS Sub_HBOS KNN Sub_KNN '
 'KMeansAD KMeansAD_U COPOD CBLOF EIF HSF_U HSF_Causal OCSVM Sub_OCSVM MCD Sub_MCD MSGeomAD KNN_MeanRef '
 'GravBits PrismAD AutoEncoder USAD TranAD').split()
C['Sub_PCA_p2']=('Sub_PCA', dict(periodicity=2, n_components=None), 0)
C['Sub_HBOS_p2']=('Sub_HBOS', dict(periodicity=2, n_bins=10), 0)
C['KMeansAD_U_p1']=('KMeansAD_U', dict(periodicity=1, n_clusters=10), 0)
C['Sub_OCSVM_p1']=('Sub_OCSVM', dict(periodicity=1, kernel='rbf'), 1)
EXTRA=['Sub_PCA_p2','Sub_HBOS_p2','KMeansAD_U_p1','Sub_OCSVM_p1']
assert len(MAIN)==len(set(MAIN))==32 and all(d in C for d in MAIN+EXTRA)
FINAL=MAIN+EXTRA
