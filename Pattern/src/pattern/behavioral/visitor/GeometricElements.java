package pattern.behavioral.visitor;

/**
 * Created by Developer in 2017.
 */
public interface GeometricElements {
    void accept(MathVisitor visitor);
}
