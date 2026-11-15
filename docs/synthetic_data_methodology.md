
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
Synthetic quantities will be generated using Python
and NumPy with a fixed random seed of 2026.

The simulation will use fictional baseline planning
quantities and variation parameters for each flavor.

All generated quantities will be positive integers.

The final numerical parameters and distribution
choice will be documented before generating data.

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
