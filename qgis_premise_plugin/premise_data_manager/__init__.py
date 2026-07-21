def classFactory(iface):
    from .premise_data_manager import PremiseDataManagerPlugin
    return PremiseDataManagerPlugin(iface)
