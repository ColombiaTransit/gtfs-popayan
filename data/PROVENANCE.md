# Where the data comes from

Made on 22 December 2026 from:

- **Field study of Movilidad Futura, April to June 2022:** a workbook with a map, a street list, the headway, the length and the round trip time of 25 routes. The workbook itself is not in this repository. Its values are in [a table](../research/field-studies-2022.csv) and its street lists in the `research/itineraries-2022-*.json` files.
- **OpenStreetMap:** streets, crossings, landmarks, neighbourhoods and bus stops.
- **Mobility study of 2015:** first and last departure per company.

| File | Contents |
|---|---|
| `routes.csv` | Routes. The id is the code in the study, such as `tl1bt`: company, number, and `bt` for a bus or `m` for a minibus |
| `stops.csv` | Stops. `osm-…` is a stop in OpenStreetMap, `e-…` is an estimate |
| `patterns.csv` | Stop order per direction, with the distance along the line in metres, the run time in seconds and the headsign |
| `shapes.csv` | Route lines |
| `service.csv` | Service hours and headway per direction and day type |

## How it was made

- **Age of the maps:** most are screenshots of March 2020 that the study of 2022 uses.
- **Placing the maps:** all maps show the street network of the city. Each one was fitted on OpenStreetMap by matching that network. The lines of the return direction are 5 to 9 metres from the nearest street on most maps. The outbound lines are drawn a few pixels to the side, so they are 9 to 23 metres off. The maps of 9M have a smaller scale and were fitted on the other maps.
- **Tracing:** each direction was calculated as the best path over the streets along its coloured line. In total about 150 metres go against a one-way street.
- **Sotracauca 1 and 9 and Translibertad 2:** their maps have one colour for both directions. The street lists show which street belongs to which direction.
- **Length:** for 21 routes the length is within 6 percent of the length in the study. Translibertad 3 (33 km against 39) agrees with the 32 km that another part of the study gives. Transpubenza 8M is 13 percent longer, and 9M is shorter because it is cut.
- **Transpubenza 9M:** cut at Río Blanco, the terminus since April 2026.
- **Stops:** existing stops within 18 metres on the right-hand side of the road come first. The rest were placed just before a crossing: 200 to 460 metres apart in town and 400 to 1200 metres where there are few streets. Routes on the same street share their stops.
- **Names:** the crossing, or the street with the nearest neighbourhood. A landmark is in brackets when it is close. Streets north of the centre have the word Norte, also where OpenStreetMap leaves it out.
- **Termini of the companies:** Sede Translibertad and Sede Transpubenza are the depots in the study, on Calle 5 in the west of the city.

Older scripts, the partial feeds of 2022 and more notes are in the repository history up to commit `1bdf2d0`.
