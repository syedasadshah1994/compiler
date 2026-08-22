namespace BernsteinVazirani {

    open Microsoft.Quantum.Intrinsic;

    operation HiddenStringOracle(
        input : Qubit[],
        output : Qubit
    ) : Unit is Adj + Ctl {

        CNOT(input[0], output);
        CNOT(input[1], output);
        CNOT(input[3], output);
    }

    operation RunBV() : Result[] {

        use input = Qubit[4];
        use output = Qubit();

        X(output);
        H(output);

        for q in input {
            H(q);
        }

        HiddenStringOracle(input, output);

        for q in input {
            H(q);
        }

        mutable results = [];

        for q in input {
            set results += [M(q)];
        }

        ResetAll(input);
        Reset(output);

        return results;
    }
}