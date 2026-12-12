# Diccionario de datos

Los ejemplos ilustran el formato de cada campo; no representan una única fila de datos.

## 1. Período — 4 campos

| Campo | Tipo de dato | Descripción | Unidad o valores | Ejemplo |
|---|---|---|---|---|
| `Year` | Entero | Año de la operación reportada. | Año calendario. | `2023` |
| `Month` | Entero | Mes de la operación. | Entero de 1 a 12. | `1` |
| `DayOfWeek` | Entero | Día de la semana de la operación. | 1 = lunes, …, 7 = domingo. | `1` |
| `FlightDate` | Fecha | Fecha de la operación del vuelo. | Fecha calendario, formato AAAA-MM-DD. | `2023-01-02` |

## 2. Aerolínea y número de vuelo — 2 campos

| Campo | Tipo de dato | Descripción | Unidad o valores | Ejemplo |
|---|---|---|---|---|
| `Reporting_Airline` | Texto | Código único de la aerolínea reportante. Puede incluir un sufijo numérico cuando un código ha tenido distintos usuarios históricos. | Código de catálogo; conservar caracteres y sufijos. | `9E` |
| `Flight_Number_Reporting_Airline` | Texto | Número de vuelo de la aerolínea reportante. | Identificador textual; no es una cantidad para operaciones aritméticas. | `3324` |

## 3. Aeropuerto de origen — 5 campos

| Campo | Tipo de dato | Descripción | Unidad o valores | Ejemplo |
|---|---|---|---|---|
| `OriginAirportID` | Entero | Identificador único del aeropuerto de origen. | Identificador positivo; validar con catálogo de aeropuertos. | `11298` |
| `Origin` | Texto | Código del aeropuerto de origen. | Código de aeropuerto; conservar como texto. | `DFW` |
| `OriginCityName` | Texto | Nombre de la ciudad asociada con el aeropuerto de origen. | Texto; puede representar un área servida por el aeropuerto. | `Dallas/Fort Worth, TX` |
| `OriginState` | Texto | Código del estado o territorio del aeropuerto de origen. | Código textual de estado o territorio. | `TX` |
| `OriginStateName` | Texto | Nombre del estado o territorio del aeropuerto de origen. | Texto. | `Texas` |

## 4. Aeropuerto de destino — 5 campos

| Campo | Tipo de dato | Descripción | Unidad o valores | Ejemplo |
|---|---|---|---|---|
| `DestAirportID` | Entero | Identificador único del aeropuerto de destino. | Identificador positivo; validar con catálogo. | `12478` |
| `Dest` | Texto | Código del aeropuerto de destino. | Código de aeropuerto; conservar como texto. | `JFK` |
| `DestCityName` | Texto | Nombre de la ciudad asociada con el aeropuerto de destino. | Texto. | `New York, NY` |
| `DestState` | Texto | Código del estado o territorio del aeropuerto de destino. | Código textual de catálogo. | `NY` |
| `DestStateName` | Texto | Nombre del estado o territorio del aeropuerto de destino. | Texto. | `New York` |

## 5. Desempeño de salida — 5 campos

| Campo | Tipo de dato | Descripción | Unidad o valores | Ejemplo |
|---|---|---|---|---|
| `CRSDepTime` | Hora | Hora de salida programada según el sistema de reservas CRS. | Hora local HHMM. | `0800` |
| `DepTime` | Hora | Hora real de salida de puerta; no equivale a la hora de despegue. | Hora local HHMM; puede faltar según el estado de la operación. | `0820` |
| `DepDelayMinutes` | Numérico | Retraso de salida en minutos, con los anticipos fijados en cero. | Número mayor o igual a cero cuando existe un valor válido. | `20.00` |
| `DepDel15` | Indicador binario | Indicador de salida con retraso de 15 minutos o más. | 1 = sí; 0 = no; vacío = sin dato. | `1.00` |
| `TaxiOut` | Numérico | Tiempo de rodaje de salida. | Minutos; valor no negativo cuando es válido. | `12.00` |

## 6. Desempeño de llegada — 5 campos

| Campo | Tipo de dato | Descripción | Unidad o valores | Ejemplo |
|---|---|---|---|---|
| `TaxiIn` | Numérico | Tiempo de rodaje de llegada. | Minutos; valor no negativo cuando es válido. | `8.00` |
| `CRSArrTime` | Hora | Hora de llegada programada según CRS. | Hora local del destino, HHMM. | `1100` |
| `ArrTime` | Hora | Hora real de llegada a puerta; no es la hora de aterrizaje. | Hora local del destino, HHMM; puede faltar. | `1125` |
| `ArrDelayMinutes` | Numérico | Retraso de llegada en minutos, con los anticipos fijados en cero. | Número mayor o igual a cero cuando existe un valor válido. | `25.00` |
| `ArrDel15` | Indicador binario | Indicador de llegada con retraso de 15 minutos o más. | 1 = sí; 0 = no; vacío = sin dato. | `1.00` |

## 7. Cancelaciones y desvíos — 3 campos

| Campo | Tipo de dato | Descripción | Unidad o valores | Ejemplo |
|---|---|---|---|---|
| `Cancelled` | Indicador binario | Indicador de vuelo cancelado. | 1 = sí; 0 = no; vacío = sin dato. | `0.00` |
| `CancellationCode` | Texto | Motivo reportado de cancelación. | A, B, C o D; Vacío cuando no corresponde o falta información. | `B` |
| `Diverted` | Indicador binario | Indicador de vuelo desviado. | 1 = sí; 0 = no; vacío = sin dato. | `0.00` |

## 8. Resumen del vuelo — 4 campos

| Campo | Tipo de dato | Descripción | Unidad o valores | Ejemplo |
|---|---|---|---|---|
| `ActualElapsedTime` | Numérico | Tiempo real transcurrido de la operación entre salida y llegada a puerta. | Minutos; no confundir con tiempo exclusivamente en el aire. | `193.00` |
| `AirTime` | Numérico | Tiempo del vuelo en el aire. | Minutos. | `175.00` |
| `Flights` | Conteo | Número de vuelos representados por el registro. | Conteo; verificar el valor 1 antes de asumir una fila por vuelo. | `1.00` |
| `Distance` | Numérico | Distancia entre los aeropuertos de la operación. | Millas; no kilómetros ni distancia de trayectoria medida. | `1391.00` |

## 9. Causas de retraso — 5 campos

| Campo | Tipo de dato | Descripción | Unidad o valores | Ejemplo |
|---|---|---|---|---|
| `CarrierDelay` | Numérico | Minutos atribuidos a circunstancias bajo control de la aerolínea, como mantenimiento o tripulación. | Minutos no negativos cuando corresponde reportarlos. | `10.00` |
| `WeatherDelay` | Numérico | Minutos de retraso atribuidos a condiciones meteorológicas extremas. | Minutos no negativos; no es precipitación, temperatura ni viento. | `5.00` |
| `NASDelay` | Numérico | Minutos atribuidos al sistema aéreo nacional: tráfico, control aéreo, operaciones y clima no extremo. | Minutos no negativos cuando corresponde. | `8.00` |
| `SecurityDelay` | Numérico | Minutos atribuidos a problemas de seguridad, como evacuaciones o interrupciones del control de pasajeros. | Minutos no negativos cuando corresponde. | `0.00` |
| `LateAircraftDelay` | Numérico | Minutos atribuidos a la llegada tardía de la aeronave de una operación anterior. | Minutos no negativos cuando corresponde. | `12.00` |

## 10. Retorno a puerta en origen — 3 campos

| Campo | Tipo de dato | Descripción | Unidad o valores | Ejemplo |
|---|---|---|---|---|
| `FirstDepTime` | Hora | Primera hora de salida de puerta en el aeropuerto de origen, para el contexto de retorno a puerta. | Hora local HHMM; Vacío si no se reporta. | `0800` |
| `TotalAddGTime` | Numérico | Tiempo total en tierra fuera de puerta por retornos a puerta o vuelo cancelado. | Minutos; no confundir con TaxiOut. | `40.00` |
| `LongestAddGTime` | Numérico | Mayor intervalo en tierra fuera de puerta por retorno a puerta o vuelo cancelado. | Minutos; comparar con el total cuando ambos sean válidos. | `25.00` |

## 11. Códigos y convenciones

### Día de la semana

| Código | Significado |
|---|---|
| 1 | Lunes |
| 2 | Martes |
| 3 | Miércoles |
| 4 | Jueves |
| 5 | Viernes |
| 6 | Sábado |
| 7 | Domingo |

### Motivo de cancelación

| Código | Significado |
|---|---|
| A | Aerolínea |
| B | Meteorología |
| C | Sistema aéreo nacional |
| D | Seguridad |

### Indicadores

| Valor | Significado |
|---|---|
| 1 o 1.00 | Sí: ocurre el evento indicado. |
| 0 o 0.00 | No: no ocurre el evento indicado. |
| Vacío | Sin dato o no aplicable; no equivale automáticamente a cero. |

### Horarios y medidas

- **HHMM:** hora local de 24 horas; por ejemplo, `0800` representa las 08:00 y `2400`, la medianoche.
- **Minutos de retraso:** los campos `DepDelayMinutes` y `ArrDelayMinutes` representan los anticipos como cero.
- **Distancia:** se expresa en millas.
- **WeatherDelay:** no representa todo el efecto del clima, pues otras categorías también pueden incluir componentes meteorológicos.
