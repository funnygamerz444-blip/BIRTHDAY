import java.util.*;
import java.time.*;

/** Small standalone validation/scoring engine used by the birthday project. */
public class BirthdayEngine {
    private static final String ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789";
    public static boolean validRoom(String code) { return code != null && code.toUpperCase(Locale.ROOT).matches("[A-HJ-NP-Z2-9]{4,8}"); }
    public static String makeRoom() { Random r = new Random(); StringBuilder s = new StringBuilder(); for(int i=0;i<6;i++) s.append(ALPHABET.charAt(r.nextInt(ALPHABET.length()))); return s.toString(); }
    public static int clampScore(int score) { return Math.max(0, Math.min(999999, score)); }
    public static String card(String name, String message) { return "Happy Birthday, " + clean(name) + "!\n" + clean(message) + "\n— MAKE BY LDR"; }
    private static String clean(String s) { return s == null ? "" : s.replaceAll("[<>\\p{Cntrl}]", " ").trim(); }
    public static void main(String[] args) {
        String command = args.length == 0 ? "help" : args[0];
        switch(command) {
            case "room": System.out.println(makeRoom()); break;
            case "validate": System.out.println(validRoom(args.length>1?args[1]:"") ? "VALID" : "INVALID"); break;
            case "score": int n=0; try { n=Integer.parseInt(args.length>1?args[1]:"0"); } catch(NumberFormatException ignored) {} System.out.println(clampScore(n)); break;
            case "card": System.out.println(card(args.length>1?args[1]:"Jiha",args.length>2?args[2]:"Wishing you a lovely day!")); break;
            default: System.out.println("BirthdayEngine commands: room | validate CODE | score NUMBER | card NAME MESSAGE");
        }
    }
}
