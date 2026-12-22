package sdk

import (
	"fmt"

	rpc "github.com/cameraui/rpc/go"
)

// StorageController owns every DeviceStorage a plugin uses: the plugin-scoped
// one plus a storage per adopted camera and per registered sensor. Instances
// are cached by scope, so repeated lookups return the same storage.
type StorageController struct {
	client      *rpc.Client
	persistence configPersistence
	pluginInfo  PluginInfo
	logger      *Logger
	storages    map[string]*DeviceStorage
}

func newStorageController(client *rpc.Client, persistence configPersistence, pluginInfo *PluginInfo, logger *Logger) *StorageController {
	return &StorageController{
		client:      client,
		persistence: persistence,
		pluginInfo:  *pluginInfo,
		logger:      logger,
		storages:    make(map[string]*DeviceStorage),
	}
}

func (sc *StorageController) createStorage(scope string) (*DeviceStorage, error) {
	if scope != "plugin" {
		return nil, fmt.Errorf("unsupported storage scope: %s", scope)
	}

	if existing := sc.storages[scope]; existing != nil {
		return existing, nil
	}

	storage := newDeviceStorage(sc.persistence, storeLocation{kind: storeLocationPlugin}, sc.logger)
	sc.storages[scope] = storage

	ns := getPluginNamespaces(sc.pluginInfo.ID)
	cleanup, err := registerHandler(sc.client, ns.PluginStorageRPC, storage)
	if err != nil {
		return nil, fmt.Errorf("failed to register storage RPC handler: %w", err)
	}
	storage.closeHandler = cleanup

	return storage, nil
}

func (sc *StorageController) createCameraStorage(cameraID string) (*DeviceStorage, error) {
	key := "camera." + cameraID
	storage := sc.storages[key]
	if storage == nil {
		loc := storeLocation{kind: storeLocationCamera, cameraID: cameraID}
		storage = newDeviceStorage(sc.persistence, loc, sc.logger)
		sc.storages[key] = storage
	}

	// a re-added camera reuses the released storage, only the handler needs to come back
	if storage.closeHandler == nil {
		ns := getPluginCameraNamespaces(sc.pluginInfo.ID, cameraID)
		cleanup, err := registerHandler(sc.client, ns.CameraStorageRPC, storage)
		if err != nil {
			return nil, fmt.Errorf("failed to register camera storage RPC: %w", err)
		}
		storage.closeHandler = cleanup
	}

	return storage, nil
}

func (sc *StorageController) createSensorStorage(sensorID string) (*DeviceStorage, error) {
	// sensorID must be the persistent id, stable across restarts
	key := "sensor." + sensorID
	if existing := sc.storages[key]; existing != nil {
		return existing, nil
	}

	loc := storeLocation{kind: storeLocationSensor, sensorID: sensorID}
	storage := newDeviceStorage(sc.persistence, loc, sc.logger)
	sc.storages[key] = storage

	ns := getPluginSensorNamespaces(sc.pluginInfo.ID, sensorID)
	cleanup, err := registerHandler(sc.client, ns.SensorStorageRPC, storage)
	if err != nil {
		return nil, fmt.Errorf("failed to register sensor storage RPC: %w", err)
	}
	storage.closeHandler = cleanup

	return storage, nil
}

func (sc *StorageController) releaseCameraStorage(cameraID string) {
	// a released camera can come back via toggle, only the handler goes away
	if storage := sc.storages["camera."+cameraID]; storage != nil {
		storage.unregister()
	}
}

func (sc *StorageController) close() {
	// saves stay in order on the one config document, only the handler drains overlap
	unregisters := make([]func(), 0, len(sc.storages))
	for _, storage := range sc.storages {
		if err := storage.Save(); err != nil {
			storage.logger.Error("store: close save failed:", err)
		}
		unregisters = append(unregisters, storage.unregister)
	}
	runTogether(unregisters)
}
