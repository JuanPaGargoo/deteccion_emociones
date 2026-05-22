# AVISO DE PRIVACIDAD

**Proyecto:** Detección de emociones de un usuario mediante visión por computadora
para mejorar la interacción hombre-máquina

**Responsables del tratamiento:**
- Juan Pablo García González — N° de control 22121328
- García Ramírez Neftalí Odín — N° de control 22121291

**Institución:** Instituto Tecnológico de Morelia, Departamento de Sistemas y
Computación.

**Asesoría académica:** Dr. Rogelio Ferreira Escutia (asesor externo) y M.C.
J. Guadalupe (asesor interno). Maestra de Teoría: Kenia Aline Ayala Robles.

**Marco normativo:** Ley General de Protección de Datos Personales en Posesión
de Sujetos Obligados (LGPDPPSO, DOF, 2017) y, supletoriamente, Ley Federal de
Protección de Datos Personales en Posesión de los Particulares (LFPDPPP, 2010).

---

## 1. Datos personales recabados

Durante las sesiones de validación se recabarán únicamente los siguientes datos:

- **Datos biométricos transitorios:** imagen facial capturada por cámara web,
  utilizada exclusivamente en memoria volátil para la predicción del modelo.
  **No se almacenará de forma persistente en ningún medio.**
- **Datos derivados (sí se almacenan):** etiqueta de la emoción predicha,
  probabilidad asociada y métricas de desempeño (FPS, latencia).
- **Identificador pseudoanónimo:** código alfanumérico de 12 caracteres generado
  aleatoriamente, sin vínculo directo con la identidad del titular.

## 2. Finalidades del tratamiento

Los datos serán utilizados únicamente para los siguientes fines, todos de
carácter académico y no lucrativo:

a) Evaluar el desempeño del sistema prototipo en condiciones reales.
b) Generar métricas agregadas (accuracy, F1, matriz de confusión) para el
   reporte final de validación.
c) Documentar el caso de estudio en publicaciones académicas derivadas del
   proyecto.

El sistema **no se utilizará** para tomar decisiones que afecten derechos,
oportunidades o tratos del titular (no discriminación algorítmica).

## 3. Fundamento legal

El tratamiento se sustenta en el consentimiento expreso y por escrito del
titular conforme al artículo 21 de la LGPDPPSO, requerido por tratarse de
datos biométricos clasificados como sensibles.

## 4. Transferencias

Los datos **no se transferirán** a terceros nacionales o extranjeros.
Permanecerán bajo el resguardo del equipo del proyecto y del Instituto
Tecnológico de Morelia.

## 5. Medidas de seguridad

- Las imágenes faciales se procesan en memoria RAM y se descartan al
  siguiente frame; **no se persisten en disco**.
- Los registros derivados se almacenan en una base de datos PostgreSQL con
  control de acceso por credenciales.
- Cifrado AES-256 en reposo y TLS en tránsito cuando aplique.
- Acceso restringido al equipo del proyecto.
- Borrado seguro de todos los registros al concluir el estudio.

## 6. Derechos ARCO

El titular podrá ejercer en todo momento sus derechos de **Acceso,
Rectificación, Cancelación y Oposición** sobre sus datos, mediante solicitud
escrita dirigida al equipo del proyecto al correo institucional de los
responsables.

## 7. Revocación del consentimiento

El titular podrá revocar su consentimiento en cualquier momento, sin
consecuencias académicas ni de otra índole, mediante notificación escrita.
La revocación implicará el borrado inmediato de los registros asociados a su
código pseudoanónimo.

## 8. Cambios al aviso de privacidad

Cualquier modificación a este aviso será notificada por escrito a los
participantes activos del estudio.

---

**Fecha de emisión:** _________________  
**Versión:** 1.0
