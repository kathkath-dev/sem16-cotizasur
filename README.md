# CotizaSur - referencia operativa del paquete
El enunciado y la rubrica estan en el PDF del directorio superior. Este archivo solo explica los insumos.
Trabaje desde proyecto/. Entorno dedicado, datos ficticios; no se suministran claves reales.
Si el proyecto Compose sem16 ya existe y no es suyo, cambie -p consistentemente antes de usarlo.
No arranque simultaneamente el servidor manual, Compose web y el tunel en el puerto 18016.

## 1. Preparacion y comprobaciones
Registre versiones de Python, Git, Docker, Compose, Terraform, Ansible y kubectl/Minikube.
Ejecute python preparar.py y python -m unittest -v. preparar.py no rota claves existentes.
Cree su repositorio en esta carpeta, no en la raiz superior del ZIP.
No incluya secrets/, .env, estados de Terraform, entorno virtual ni evidencias en el repositorio.
El alumno debe documentar versiones resueltas, commit y digests: las etiquetas de imagen pueden cambiar.

## 2. Instalacion manual de la API (PowerShell)
Solo PostgreSQL se ejecuta en Docker en esta fase. Se evalua la instalacion manual de la API y se declara este limite.
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
docker compose -p sem16 -f compose.yaml -f compose.host.yaml up -d db
$env:DB_HOST="127.0.0.1"
$env:DB_PORT="15432"
$env:DB_PASSWORD_FILE="secrets/db_app.txt"
$env:BIND_HOST="127.0.0.1"
$env:PORT="18016"
$env:RELEASE_VERSION="v1"
.venv\Scripts\python app.py
En otra terminal, desde proyecto/: python checks.py
Pare solo la API con Ctrl+C. Despues retire el contenedor db con docker compose -p sem16 down.
Conserve su volumen; no use -v. El modo IaC utilizara otro volumen, inicialmente con sus propias filas semilla.
En Linux/WSL use .venv/bin/python y export VARIABLE=valor en lugar de $env:VARIABLE="valor".
No se requiere activar el entorno virtual ni cambiar la politica de ejecucion de PowerShell.

## 3. IaC y despliegue integrado (PowerShell)
Terraform usa el daemon Docker del contexto configurado. Verifique docker context show.
Si Terraform trabaja en Linux/WSL, el socket debe pertenecer al mismo daemon. No exponga su API por TCP.
cd infra
terraform init
terraform fmt -check
terraform validate
terraform plan -out=caso.tfplan
terraform apply caso.tfplan
terraform plan
cd ..
Docker Desktop y Terraform en Windows pueden requerir la variable DOCKER_HOST con su named pipe ya autorizado.
No cambie el endpoint sin identificar el daemon real; registre cualquier bloqueo en el informe.
El archivo crea solo red y volumen locales, no la API ni una VM. prevent_destroy protege el volumen del caso.
docker build --build-arg RELEASE_VERSION=v1 -t sem16-cotizasur:v1 .
docker build --build-arg RELEASE_VERSION=v2 -t sem16-cotizasur:v2 .
$env:APP_IMAGE="sem16-cotizasur:v1"
$env:PRICING_MODE="normal"
docker compose -p sem16 -f compose.yaml -f compose.iac.yaml up -d
python checks.py
Todos los comandos posteriores de esta fase deben incluir ambos -f. No mezcle esta fase con el volumen del modo manual.
La primera inicializacion SQL solo ocurre en un volumen vacio. Cambiar el archivo de clave no cambia una clave ya almacenada en PostgreSQL.
Para Ansible use Linux/WSL desde esta misma carpeta:
ansible-playbook -i ansible/inventory.ini ansible/release.yaml --check --diff
ansible-playbook -i ansible/inventory.ini ansible/release.yaml
ansible-playbook -i ansible/inventory.ini ansible/release.yaml
La ficha de release se escribe en ansible/salida. No prueba por si sola que la API haya sido desplegada.

## 4. Persistencia, registros y pruebas
checks.py produce diez resultados JSON (nueve peticiones y una lectura de confirmacion) y termina en 0 si cumplen todos.
Registre el id de la cotizacion con total 30.00. Reinicie web y db y verifique el mismo id:
docker compose -p sem16 -f compose.yaml -f compose.iac.yaml restart web db
python checks.py --verify-id NUMERO_OBSERVADO
Reemplace NUMERO_OBSERVADO por su id real. El script espera /ready hasta 60 intentos.
No genere mas de 100 cotizaciones entre el alta y su comprobacion: GET devuelve las ultimas 100.
docker compose -p sem16 -f compose.yaml -f compose.iac.yaml logs --timestamps web
docker compose -p sem16 -f compose.yaml -f compose.iac.yaml exec web id
docker compose -p sem16 -f compose.yaml -f compose.iac.yaml config
No muestre los archivos secrets ni el contenido de Secrets de Kubernetes.

## 5. Integracion continua
Copie el contenido de proyecto/ como raiz del repositorio autorizado, incluida .github/workflows/ci.yaml.
El workflow arranca API y DB temporales en un runner Linux; no publica en su PC, clúster ni nube.
La limpieza down -v esta limitada al proyecto CI efimero del runner. No la copie al entorno evaluado.
Registre un run correcto, luego una rama con expectativa 30.00 cambiada a 31.00 en checks.py,
conserve el run fallido y revierta la expectativa para presentar otro run correcto.
Si el runner no esta habilitado, identifique la limitacion; el CI remoto no queda acreditado por mostrar el YAML.

## 6. Kubernetes (Minikube con almacenamiento dinamico disponible)
Antes de continuar detenga Compose con ambos -f y sin -v. El volumen IaC se conserva.
Compruebe kubectl config current-context, kubectl get nodes y kubectl get storageclass.
Siga k8s/README.txt para namespace y Secret. El namespace debe pertenecer exclusivamente al ejercicio.
minikube image load sem16-cotizasur:v1
minikube image load sem16-cotizasur:v2
kubectl apply -f k8s/stack.yaml
kubectl -n sem16-cotizasur rollout status deployment/db --timeout=180s
kubectl -n sem16-cotizasur rollout status deployment/web --timeout=180s
kubectl -n sem16-cotizasur get pods,deploy,svc,pvc
kubectl -n sem16-cotizasur rollout history deployment/web
kubectl -n sem16-cotizasur port-forward service/web 18016:8080
En otra terminal: python checks.py
Tres replicas Ready no acreditan alta disponibilidad de la DB: se mantiene una sola instancia PostgreSQL.
El tunel local tampoco acredita Internet o un balanceador productivo.
Registre id, reinicie el Pod web que realmente observo y verifique el id por la ruta de Service tras restablecer el tunel.
Puede escalar web a cuatro replicas, comprobarlas y volver a tres. No escale db sin una arquitectura de replicacion.

## 7. Incidente de version y retorno
Registre primero revision saludable, imageID, configuracion y pruebas de base.
kubectl -n sem16-cotizasur set image deployment/web web=sem16-cotizasur:v2
kubectl -n sem16-cotizasur set env deployment/web PRICING_MODE=broken
kubectl -n sem16-cotizasur rollout status deployment/web --timeout=180s
Hay dos cambios de plantilla, por lo que la revision anterior inmediata puede no ser la base saludable.
Reinicie el port-forward para no mantener el Pod anterior y pruebe tres POST cantidad=3, precio=10.
Registre el efecto sobre los datos ficticios: el modo broken guarda el total incorrecto; el rollback de codigo no corrige esas filas.
Defina usted mismo la decision de retorno, su comando, revision, criterio y validacion. La base v1 se conserva.
La v2 de este paquete difiere por version; el defecto funcional se activa por PRICING_MODE. Explique ambos cambios.
El historial, tiempos y evidencias deben ser los observados, no los del dossier sintetico.

## 8. Cierre
Conserve los datos hasta terminar la revision. Termine tuneles y detenga solo servicios propios.
Registre volumen/PVC y responsable de retiro. No use docker system prune ni borre namespaces ajenos.
No ejecute terraform destroy para la entrega: el volumen tiene prevent_destroy.
El cierre evaluado es inventario, respaldo y plan de retiro; no exige destruir evidencia.
