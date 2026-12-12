package pattern.creational.factory;

/**
 * Created by Developer in 2017.
 * Create a Factory generator/producer class to get factories by passing an information such as Type or Paint
 */
public class FactoryProducer {
    public static AbstractFactory getFactory(String choice){

        if(choice.equalsIgnoreCase("SHAPE")){
            return new ShapeFactory();

        }else if(choice.equalsIgnoreCase("COLOR")){
            return new ColorFactory();
        }

        return null;
    }
}