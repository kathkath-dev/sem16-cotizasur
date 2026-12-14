Namespace dedicado: sem16-cotizasur. Verificar contexto antes de aplicar.
1. Aplicar solo namespace: kubectl create namespace sem16-cotizasur
   Si ya existe, verificar su pertenencia; no usar un namespace ajeno.
2. Crear Secret sin mostrar su contenido:
   kubectl -n sem16-cotizasur create secret generic db-claves --from-file=db_admin=secrets/db_admin.txt --from-file=db_app=secrets/db_app.txt
3. Cargar ambas imagenes en el perfil Minikube real y aplicar stack.yaml.
4. DB y PVC son exclusivos del caso y distintos del volumen Compose.
No incluir un volcado del Secret en la entrega. No borrar PVC como forma de rollback.
