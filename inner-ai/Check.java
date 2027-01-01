/* Host-side test only. Run javac InnerAI.java Check.java, then java Check. */
public final class Check {
    public static void main(String[] args) {
        String input = "111010000111001100011011100010101001010111001110";
        String forecast = "000000000000000000000010100010101001010111001110";
        byte[] q = new byte[3];
        InnerAI.reset(q);
        for (int i=0; i<input.length(); i++) {
            if (InnerAI.predict(q) != forecast.charAt(i)-'0') throw new AssertionError(i);
            if (!InnerAI.observe(q, (byte)(input.charAt(i)-'0'))) throw new AssertionError(i);
        }
        if (InnerAI.observe(q, (byte)2)) throw new AssertionError("Invalid input accepted");
        if (q[0]+116 != 15 || q[1]+116 != 37 || q[2]+116 != 97)
            throw new AssertionError("Final state");
        System.out.println("48 forecasts, invalid input and final state passed.");
    }
}
