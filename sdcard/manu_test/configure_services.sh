#!/bin/sh
# Xiaomi MJSXJ02CM Service Configuration Script
# Installs and launches services supervised by runit

HACKS_DIR=/mnt/sdcard/hacks
SERVICES_DIR=/mnt/data/etc/runit

install_service() {
	hackName=$1
	serviceDir=${HACKS_DIR}/${hackName}/meta/service

	if [ -d "${serviceDir}" ] && [ -f "${serviceDir}/.enable" ]; then
		for service in ${serviceDir}/* ; do
			[ -f "${service}" ] || continue
			serviceName=$(basename "${service}")
			[ "${serviceName}" = ".enable" ] && continue
			
			hackServiceDir="${SERVICES_DIR}/${hackName}-${serviceName}"
			mkdir -p "${hackServiceDir}"
			cp "${service}" "${hackServiceDir}/run"
			chmod +x "${hackServiceDir}/run"
		done
	fi
}

install_services() {
	rm -rf "${SERVICES_DIR}"
	mkdir -p "${SERVICES_DIR}"

	for hack in ${HACKS_DIR}/* ; do
		if [ -d "${hack}" ]; then
			hackName=$(basename "${hack}")
			install_service "${hackName}"
		fi
	done

	export PATH=$PATH:${HACKS_DIR}/runit/bin
	runsvdir "${SERVICES_DIR}" &
}

if [ -z "$1" ]; then
	install_services
else
	install_service "$1"
fi
