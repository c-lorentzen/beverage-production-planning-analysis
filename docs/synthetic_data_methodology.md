
# Synthetic Data Generation Methodology

## Project Scope
- Product family: Four Loko
- Flavors: Uva, Gold, Ponche de Frutas, Sandia,
  Black, Blue, and Green
- Production lines: 1
- Package configuration: 12 cans of 695 mL
- Planning quantity unit: cases

## Dataset Structure
- 16 simulated months
- 7 flavors
- 112 monthly planning observations
- One observation per month and flavor

## Generation Method

The dataset will be generated using Python and NumPy.

- Random seed: 2026
- Distribution: Normal
- Standard deviation: 15% of each flavor's baseline
- Observations: 16 months per flavor
- Quantity unit: Cases
- Minimum generated quantity: 1 case

### Fictional Simulation Parameters

| Flavor           | Baseline Cases | Standard Deviation |
|      ---         |----            |----                |
| Uva              | 1200           | 180                |
| Gold             | 1500           | 225                |
| Ponche de Frutas | 1000           | 150                |
| Sandia           | 1300           | 195                |
| Black            | 850            | 127.5              |
| Blue             | 1150           | 172.5              |
| Green            | 950            | 142.5              |

### Simulation Assumptions

Each monthly planning quantity will be simulated
independently using a normal distribution.

Generated values will be rounded to whole cases
and limited to a minimum of one case.

No trend or seasonality is included.

The baseline quantities and variation levels are
fictional and do not reproduce the company's
historical numerical statistics.

The results will represent simulated planning
behavior, not actual company production output.

## Data Privacy
Historical company planning and forecast records
remain private and outside the Git repository.

The public dataset and simulation parameters must
not reproduce or disclose confidential company values.

## Interpretation
The dataset represents simulated production planning
quantities, not actual production output.

Statistical results will describe the synthetic
dataset and will not be presented as findings about
the company's actual performance.

## Statistical Reference

The statistical foundation for the simulation is
the Normal model and z-score transformation
explained in Chapter 5 of Stats: Data and Models.

The textbook defines:

z = (x - mu) / sigma

Rearranging the relationship gives:

x = mu + sigma * z

The project adapts this relationship by rounding
simulated values to whole cases and enforcing
a minimum of one case.

The 15% standard deviation and flavor-specific
baseline quantities are fictional assumptions,
not parameters obtained from company data.

Reference:
De Veaux, R. D., Velleman, P. F., & Bock, D. E.
(2020). Stats: Data and Models (5th ed.).
Pearson. Chapter 5, p. 134.
